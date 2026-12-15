def rotate_left(items: list[int], k: int) -> list[int]:
    """Rotate items left by k places; k may exceed the length."""
    if not items:
        return []
    k %= len(items)
    return items[k:] + items[:k]
