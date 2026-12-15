def primes(n: int) -> list[int]:
    if n < 2:
        return []
    composite = bytearray(n + 1)
    out = []
    for i in range(2, n + 1):
        if not composite[i]:
            out.append(i)
            for j in range(i * i, n + 1, i):
                composite[j] = 1
    return out
