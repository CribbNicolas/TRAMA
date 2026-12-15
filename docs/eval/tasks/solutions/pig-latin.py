from __future__ import annotations


def translate(phrase: str) -> str:
    return " ".join(_word(word) for word in phrase.split())


def _word(word: str) -> str:
    if word[0] in "aeiou" or word.startswith(("xr", "yt")):
        return word + "ay"
    i = 0
    while i < len(word):
        if word[i] in "aeiou":
            break
        if word.startswith("qu", i):
            i += 2
            break
        if word[i] == "y" and i > 0:
            break
        i += 1
    return word[i:] + word[:i] + "ay"
