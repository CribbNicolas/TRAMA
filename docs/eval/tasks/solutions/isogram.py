from __future__ import annotations


def is_isogram(phrase: str) -> bool:
    letters = [c.lower() for c in phrase if c.isalpha()]
    return len(letters) == len(set(letters))
