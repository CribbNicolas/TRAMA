def floor_div_mod(a: int, b: int) -> tuple[int, int]:
    """Return (quotient, remainder) with the quotient rounded towards negative infinity."""
    return divmod(a, b)
