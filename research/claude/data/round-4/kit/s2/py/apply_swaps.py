def apply_swaps(xs: list[int], swaps: list[tuple[int, int]]) -> list[int]:
    """Apply position swaps in order, skipping any swap with an out-of-range position."""
    result = list(xs)
    n = len(result)
    for i, j in swaps:
        if 0 <= i < n and 0 <= j < n:
            result[i], result[j] = result[j], result[i]
    return result
