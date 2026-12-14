import operator

OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}


def rpn(tokens: list[str]) -> float:
    stack: list[float] = []
    for t in tokens:
        if t in OPS:
            if len(stack) < 2:
                raise ValueError("stack underflow")
            b = stack.pop()
            a = stack.pop()
            if t == "/" and b == 0:
                raise ValueError("division by zero")
            stack.append(OPS[t](a, b))
        else:
            try:
                stack.append(float(t))
            except ValueError:
                raise ValueError(f"bad token {t!r}")
    if len(stack) != 1:
        raise ValueError(f"expected one value, found {len(stack)}")
    return stack[0]
