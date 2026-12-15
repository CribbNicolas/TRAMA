def sign(n: int) -> str:
    if n < 0:
        return "neg"
    if n == 0:
        return "zero"
    return "pos"
