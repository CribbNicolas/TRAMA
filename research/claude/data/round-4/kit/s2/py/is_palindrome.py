def is_palindrome(text: str) -> bool:
    """Case-insensitive palindrome check over ASCII letters and digits only."""
    chars = [c.lower() for c in text if c.isascii() and c.isalnum()]
    return chars == chars[::-1]
