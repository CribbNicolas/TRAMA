import operator
import re
from typing import Optional

_INT = re.compile(r"-?[0-9]+")
_OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul}


def rpn(tokens: list[str]) -> Optional[int]:
    """Evaluate a reverse Polish expression.

    Returns the result, or None when the expression is invalid (an operator
    with fewer than two operands, an unknown token, or not exactly one value
    left at the end).
    """
    stack: list[int] = []
    for tok in tokens:
        op = _OPS.get(tok)
        if op is not None:
            if len(stack) < 2:
                return None
            right = stack.pop()
            left = stack.pop()
            stack.append(op(left, right))
        elif _INT.fullmatch(tok):
            stack.append(int(tok))
        else:
            return None
    if len(stack) != 1:
        return None
    return stack[0]
