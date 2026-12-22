from __future__ import annotations


class Failure(Exception):
    """The declared failure: raise it, with any message."""


DIGITS = {
    " _ | ||_|   ": "0", "     |  |   ": "1", " _  _||_    ": "2", " _  _| _|   ": "3", "   |_|  |   ": "4",
    " _ |_  _|   ": "5", " _ |_ |_|   ": "6", " _   |  |   ": "7", " _ |_||_|   ": "8", " _ |_| _|   ": "9",
}


def convert(rows: list[str]) -> str:
    if len(rows) % 4 != 0:
        raise Failure("the number of lines is not a multiple of four")
    if any(len(row) % 3 != 0 for row in rows):
        raise Failure("the number of columns is not a multiple of three")
    lines = []
    for top in range(0, len(rows), 4):
        cells = range(0, len(rows[top]), 3)
        lines.append("".join(DIGITS.get("".join(row[at:at + 3] for row in rows[top:top + 4]), "?") for at in cells))
    return ",".join(lines)
