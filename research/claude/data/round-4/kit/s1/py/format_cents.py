def format_cents(cents: int) -> str:
    """Format an amount of cents as units with exactly two decimals, e.g. -1234 -> '-12.34'."""
    sign = "-" if cents < 0 else ""
    units, rem = divmod(abs(cents), 100)
    return f"{sign}{units}.{rem:02d}"
