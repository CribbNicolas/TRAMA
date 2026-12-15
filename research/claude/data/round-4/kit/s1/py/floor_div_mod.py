def floor_div_mod(a: int, b: int) -> tuple[int, int]:
    """Floor division and the matching remainder (zero or with the sign of b)."""
    return divmod(a, b)
