from itertools import groupby


def rle(text: str) -> str:
    """Run-length encode: each run becomes the letter followed by its length."""
    return "".join(f"{ch}{sum(1 for _ in run)}" for ch, run in groupby(text))
