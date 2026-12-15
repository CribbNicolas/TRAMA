def truncate(text: str, n: int) -> str:
    """Shorten text to n code points followed by '...' when it is longer than n."""
    if len(text) <= n:
        return text
    return text[:n] + "..."
