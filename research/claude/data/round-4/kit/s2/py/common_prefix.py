def common_prefix(texts: list[str]) -> str:
    """Return the longest common prefix of all texts (empty for an empty list)."""
    if not texts:
        return ""
    shortest = min(texts, key=len)
    for i, ch in enumerate(shortest):
        if any(t[i] != ch for t in texts):
            return shortest[:i]
    return shortest
