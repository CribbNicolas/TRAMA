from __future__ import annotations


ANIMALS = [
    ("fly", ""),
    ("spider", "It wriggled and jiggled and tickled inside her."),
    ("bird", "How absurd to swallow a bird!"),
    ("cat", "Imagine that, to swallow a cat!"),
    ("dog", "What a hog, to swallow a dog!"),
    ("goat", "Just opened her throat and swallowed a goat!"),
    ("cow", "I don't know how she swallowed a cow!"),
    ("horse", "She's dead, of course!"),
]


def recite(start_verse: int, end_verse: int) -> list[str]:
    lines: list[str] = []
    for verse in range(start_verse, end_verse + 1):
        if lines:
            lines.append("")
        lines += _verse(verse - 1)
    return lines


def _verse(i: int) -> list[str]:
    animal, remark = ANIMALS[i]
    lines = [f"I know an old lady who swallowed a {animal}."]
    if i == len(ANIMALS) - 1:
        return lines + [remark]
    if remark:
        lines.append(remark)
    for j in range(i, 0, -1):
        prey = ANIMALS[j - 1][0]
        if prey == "spider":
            prey = "spider that wriggled and jiggled and tickled inside her"
        lines.append(f"She swallowed the {ANIMALS[j][0]} to catch the {prey}.")
    lines.append("I don't know why she swallowed the fly. Perhaps she'll die.")
    return lines
