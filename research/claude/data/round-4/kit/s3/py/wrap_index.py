def wrap_index(i: int, n: int) -> int:
    """Map position i onto a ring of n slots, giving a value in 0..n-1."""
    return i % n
