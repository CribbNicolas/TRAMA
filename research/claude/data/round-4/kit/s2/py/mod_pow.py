def mod_pow(base: int, exp: int, m: int) -> int:
    """Return base**exp mod m (0 when m == 1, including exp == 0)."""
    return pow(base, exp, m)
