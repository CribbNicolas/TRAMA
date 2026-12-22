from __future__ import annotations


def rotate(text: str, shift_key: int) -> str:
    out = ""
    for c in text:
        if "a" <= c <= "z" or "A" <= c <= "Z":
            first = ord("a") if c >= "a" else ord("A")
            out += chr((ord(c) - first + shift_key) % 26 + first)
        else:
            out += c
    return out
