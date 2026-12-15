import operator
import re

_INTEGER = re.compile(r"-?[0-9]+")
_OPERATORS = {"+": operator.add, "-": operator.sub, "*": operator.mul}


class RpnError(ValueError):
    """Raised when an RPN expression cannot be evaluated."""


def rpn(tokens: list[str]) -> int:
    """Evaluate a reverse Polish expression of integers and + - *.

    Raises RpnError on stack underflow, an invalid token, or when the
    expression does not leave exactly one value.
    """
    stack: list[int] = []
    for token in tokens:
        op = _OPERATORS.get(token)
        if op is not None:
            if len(stack) < 2:
                raise RpnError(f"operator {token!r} needs two operands")
            right = stack.pop()
            left = stack.pop()
            stack.append(op(left, right))
        elif _INTEGER.fullmatch(token):
            stack.append(int(token))
        else:
            raise RpnError(f"invalid token {token!r}")
    if len(stack) != 1:
        raise RpnError(f"expression leaves {len(stack)} values, expected 1")
    return stack[0]
