def rotate_left(xs: list[int], k: int) -> list[int]:
    """Rotate xs left by k places; the element at index k becomes first."""
    if not xs:
        return []
    k %= len(xs)
    return xs[k:] + xs[:k]
