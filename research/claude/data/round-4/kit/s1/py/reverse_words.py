def reverse_words(text: str) -> str:
    """Return the space-separated words of text in reverse order, joined by single spaces."""
    return " ".join(reversed([w for w in text.split(" ") if w]))
