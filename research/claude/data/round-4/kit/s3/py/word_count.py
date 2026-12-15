import re

_SEPARATORS = re.compile(r"[ \t\n]+")


def word_count(text: str) -> int:
    """Count maximal runs of characters other than space, tab and newline."""
    return sum(1 for word in _SEPARATORS.split(text) if word)
