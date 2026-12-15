from __future__ import annotations


def response(hey_bob: str) -> str:
    said = hey_bob.strip()
    if not said:
        return "Fine. Be that way!"
    question = said.endswith("?")
    yelling = any(c.isalpha() for c in said) and said.upper() == said
    if question and yelling:
        return "Calm down, I know what I'm doing!"
    if yelling:
        return "Whoa, chill out!"
    if question:
        return "Sure."
    return "Whatever."
