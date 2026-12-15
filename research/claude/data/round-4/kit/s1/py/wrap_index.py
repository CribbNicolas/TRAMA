def wrap_index(i: int, n: int) -> int:
    """Map i onto a ring of n slots, returning a value in [0, n)."""
    return i % n
