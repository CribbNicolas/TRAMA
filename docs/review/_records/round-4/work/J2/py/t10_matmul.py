def matmul(a: list[float], b: list[float], n: int, m: int, p: int) -> list[float]:
    if len(a) != n * m or len(b) != m * p:
        raise ValueError("bad shape")
    c = [0.0] * (n * p)
    for i in range(n):
        for k in range(m):
            aik = a[i * m + k]
            for j in range(p):
                c[i * p + j] += aik * b[k * p + j]
    return c
