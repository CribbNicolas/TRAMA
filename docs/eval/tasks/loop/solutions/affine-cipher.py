from __future__ import annotations

from dataclasses import dataclass
from math import gcd


class Failure(Exception):
    """The declared failure: raise it, with any message."""


@dataclass
class Key:
    a: int
    b: int


def translate(phrase: str, key: Key, letter) -> str:
    if gcd(key.a, 26) != 1:
        raise Failure("a and 26 must be coprime")
    out = []
    for ch in phrase.lower():
        if "a" <= ch <= "z":
            out.append(chr(97 + letter(ord(ch) - 97) % 26))
        elif "0" <= ch <= "9":
            out.append(ch)
    return "".join(out)


def encode(phrase: str, key: Key) -> str:
    text = translate(phrase, key, lambda x: key.a * x + key.b)
    return " ".join(text[at:at + 5] for at in range(0, len(text), 5))


def decode(phrase: str, key: Key) -> str:
    return translate(phrase, key, lambda y: pow(key.a, -1, 26) * (y - key.b))
