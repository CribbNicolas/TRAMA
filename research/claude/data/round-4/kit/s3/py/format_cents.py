def format_cents(cents: int) -> str:
    """Format an amount of cents as units with exactly two decimals, e.g. -12.05."""
    sign = "-" if cents < 0 else ""
    units, rest = divmod(abs(cents), 100)
    return f"{sign}{units}.{rest:02d}"
