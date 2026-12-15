def word_count(text: str) -> int:
    """Count maximal runs of characters other than space, tab and newline."""
    count = 0
    in_word = False
    for ch in text:
        if ch in " \t\n":
            in_word = False
        elif not in_word:
            in_word = True
            count += 1
    return count
