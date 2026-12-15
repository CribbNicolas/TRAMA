from itertools import groupby


def rle(text: str) -> str:
    """Run-length encode text as letter followed by run length."""
    return "".join(f"{ch}{sum(1 for _ in run)}" for ch, run in groupby(text))
