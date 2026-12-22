from __future__ import annotations

import re


def count_words(sentence: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for word in re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)*", sentence.lower()):
        counts[word] = counts.get(word, 0) + 1
    return counts
