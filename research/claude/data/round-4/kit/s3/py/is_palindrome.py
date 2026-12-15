def is_palindrome(text: str) -> bool:
    """Check whether the ASCII letters and digits of text form a case-insensitive palindrome."""
    chars = [c.lower() for c in text if c.isascii() and c.isalnum()]
    return chars == chars[::-1]
