def caesar(text: str, k: int) -> str:
    """Shift ASCII letters k places through the alphabet, preserving case."""
    shift = k % 26

    def rotate(c: str) -> str:
        if "a" <= c <= "z":
            return chr((ord(c) - 97 + shift) % 26 + 97)
        if "A" <= c <= "Z":
            return chr((ord(c) - 65 + shift) % 26 + 65)
        return c

    return "".join(map(rotate, text))
