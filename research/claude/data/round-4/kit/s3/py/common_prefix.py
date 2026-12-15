def common_prefix(texts: list[str]) -> str:
    """Return the longest common prefix of texts, compared code point by code point."""
    if not texts:
        return ""
    # The common prefix of all strings equals that of the smallest and largest.
    lo, hi = min(texts), max(texts)
    end = 0
    for a, b in zip(lo, hi):
        if a != b:
            break
        end += 1
    return lo[:end]
