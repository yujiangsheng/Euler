from euler.tools.sympy_tool import SymPyTool


def test_equation_verification_success() -> None:
    tool = SymPyTool()
    result = tool.try_verify("x^2-5*x+6=0", "x=2 or x=3")
    assert result.success is True
    assert "expected_solutions" in result.details

