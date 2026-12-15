import operator
import re

_INT_RE = re.compile(r"-?[0-9]+")
_OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul}


def rpn(tokens: list[str]) -> int:
    """Evaluate a reverse Polish expression of integers and + - *.

    Raises ValueError on a stack underflow, an invalid token, or when the
    expression does not leave exactly one value.
    """
    stack: list[int] = []
    for tok in tokens:
        op = _OPS.get(tok)
        if op is not None:
            if len(stack) < 2:
                raise ValueError(f"operator {tok!r} needs two operands")
            right = stack.pop()
            left = stack.pop()
            stack.append(op(left, right))
        elif _INT_RE.fullmatch(tok):
            stack.append(int(tok))
        else:
            raise ValueError(f"invalid token {tok!r}")
    if len(stack) != 1:
        raise ValueError(f"expected one value at the end, found {len(stack)}")
    return stack[0]
