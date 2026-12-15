def floor_div_mod(a: int, b: int) -> tuple[int, int]:
    """Floor division of a by b with the matching remainder (sign of b, or zero)."""
    return divmod(a, b)
