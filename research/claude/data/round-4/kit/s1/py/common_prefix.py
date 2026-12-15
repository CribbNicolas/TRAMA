def common_prefix(texts: list[str]) -> str:
    """Return the longest common prefix of all texts, by code point."""
    if not texts:
        return ""
    # The common prefix of all strings equals that of the lexicographic extremes.
    lo, hi = min(texts), max(texts)
    i = 0
    limit = min(len(lo), len(hi))
    while i < limit and lo[i] == hi[i]:
        i += 1
    return lo[:i]
