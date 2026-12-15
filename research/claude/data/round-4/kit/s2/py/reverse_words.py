def reverse_words(text: str) -> str:
    """Return the space-separated words of text in reverse order."""
    return " ".join(reversed(text.split()))
