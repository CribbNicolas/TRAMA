def histogram(xs: list[int]) -> list[int]:
    """Count occurrences of each value 0..9; other values are ignored."""
    counts = [0] * 10
    for x in xs:
        if 0 <= x <= 9:
            counts[x] += 1
    return counts
