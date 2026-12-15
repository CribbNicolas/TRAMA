from __future__ import annotations


def score(dice: list[int], category: str) -> int:
    faces = {"ones": 1, "twos": 2, "threes": 3, "fours": 4, "fives": 5, "sixes": 6}
    counts = sorted((dice.count(f) for f in set(dice)), reverse=True)
    if category in faces:
        return faces[category] * dice.count(faces[category])
    if category == "full house":
        return sum_of(dice) if counts == [3, 2] else 0
    if category == "four of a kind":
        for face in set(dice):
            if dice.count(face) >= 4:
                return 4 * face
        return 0
    if category == "little straight":
        return 30 if sorted(dice) == [1, 2, 3, 4, 5] else 0
    if category == "big straight":
        return 30 if sorted(dice) == [2, 3, 4, 5, 6] else 0
    if category == "choice":
        return sum_of(dice)
    if category == "yacht":
        return 50 if counts == [5] else 0
    return 0


def sum_of(dice: list[int]) -> int:
    total = 0
    for d in dice:
        total += d
    return total
