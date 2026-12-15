def truncate(text: str, n: int) -> str:
    """Return text unchanged if it has at most n code points, else its first n plus '...'."""
    if len(text) <= n:
        return text
    return text[:n] + "..."
