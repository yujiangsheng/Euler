from __future__ import annotations

from euler.tools.sympy_tool import SymPyTool


class VerificationEngine:
    def __init__(self, sympy_tool: SymPyTool):
        self._sympy = sympy_tool

    def verify_with_sympy(self, query: str, answer: str) -> dict:
        result = self._sympy.try_verify(query, answer)
        return {
            "success": result.success,
            "message": result.message,
            "details": result.details,
            "method": "sympy",
        }

