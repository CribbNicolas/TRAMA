def histogram(values: list[int]) -> list[int]:
    """Count occurrences of each value 0..9; other values are ignored."""
    counts = [0] * 10
    for v in values:
        if 0 <= v <= 9:
            counts[v] += 1
    return counts
