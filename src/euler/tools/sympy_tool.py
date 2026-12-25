from __future__ import annotations

import re
from dataclasses import dataclass

import sympy as sp


@dataclass
class SymPyCheckResult:
    success: bool
    message: str
    details: dict


class SymPyTool:
    _equation_pattern = re.compile(r"(?P<lhs>.+)=(?P<rhs>.+)")

    def try_verify(self, query: str, answer: str) -> SymPyCheckResult:
        normalized = query.strip().lower()
        if "simplify" in normalized:
            return self._verify_simplify(query, answer)
        if "=" in query:
            return self._verify_equation(query, answer)
        return SymPyCheckResult(
            success=False,
            message="No symbolic verification rule matched.",
            details={"rule": "none"},
        )

    def _verify_simplify(self, query: str, answer: str) -> SymPyCheckResult:
        expression = query.lower().replace("simplify", "", 1).strip(" :").replace("^", "**")
        if not expression:
            return SymPyCheckResult(False, "Missing expression after simplify.", {})
        try:
            expr = sp.sympify(expression)
            expected = sp.simplify(expr)
            predicted = sp.sympify(answer.strip())
            valid = sp.simplify(expected - predicted) == 0
            return SymPyCheckResult(
                success=bool(valid),
                message="Simplification checked with SymPy.",
                details={"expected": str(expected), "predicted": str(predicted)},
            )
        except Exception as exc:  # noqa: BLE001
            return SymPyCheckResult(False, f"SymPy simplify verification failed: {exc}", {})

    def _verify_equation(self, query: str, answer: str) -> SymPyCheckResult:
        match = self._equation_pattern.search(query)
        if match is None:
            return SymPyCheckResult(False, "Equation pattern not found.", {})
        lhs_raw = match.group("lhs").strip().replace("^", "**")
        rhs_raw = match.group("rhs").strip().replace("^", "**")
        variable = sp.Symbol("x")
        try:
            lhs = sp.sympify(lhs_raw)
            rhs = sp.sympify(rhs_raw)
            equation = sp.Eq(lhs, rhs)
            solutions = sp.solve(equation, variable)
            guessed_values = self._parse_answer_values(answer)
            if guessed_values:
                valid = set(map(str, solutions)) == set(map(str, guessed_values))
                return SymPyCheckResult(
                    success=valid,
                    message="Equation solved and compared.",
                    details={
                        "expected_solutions": [str(v) for v in solutions],
                        "predicted_solutions": [str(v) for v in guessed_values],
                    },
                )
            return SymPyCheckResult(
                success=True,
                message="Equation solved by SymPy; answer format not comparable.",
                details={"expected_solutions": [str(v) for v in solutions]},
            )
        except Exception as exc:  # noqa: BLE001
            return SymPyCheckResult(False, f"SymPy equation verification failed: {exc}", {})

    def _parse_answer_values(self, answer: str) -> list[sp.Expr]:
        values = re.findall(r"-?\d+(?:/\d+)?(?:\.\d+)?", answer)
        parsed: list[sp.Expr] = []
        for value in values:
            try:
                parsed.append(sp.sympify(value))
            except Exception:  # noqa: BLE001
                continue
        return parsed

