from __future__ import annotations


def solve(puzzle: str) -> dict[str, int] | None:
    left, right = puzzle.split("==")
    words = [w.strip() for w in left.split("+")]
    result = right.strip()
    weight: dict[str, int] = {}
    for word, sign in [(w, 1) for w in words] + [(result, -1)]:
        for power, letter in enumerate(reversed(word)):
            weight[letter] = weight.get(letter, 0) + sign * 10 ** power
    leading = {w[0] for w in words + [result] if len(w) > 1}
    letters = sorted(weight, key=lambda l: -abs(weight[l]))
    if len(letters) > 10:
        return None
    coefficients = [weight[l] for l in letters]
    # The most the remaining letters can still add or take away, for pruning.
    reach = [0] * (len(letters) + 1)
    for i in range(len(letters) - 1, -1, -1):
        reach[i] = reach[i + 1] + abs(coefficients[i]) * 9
    chosen = [0] * len(letters)
    used = [False] * 10

    def place(i: int, total: int) -> bool:
        if i == len(letters):
            return total == 0
        if abs(total) > reach[i]:
            return False
        for digit in range(10):
            if used[digit] or (digit == 0 and letters[i] in leading):
                continue
            used[digit] = True
            chosen[i] = digit
            if place(i + 1, total + coefficients[i] * digit):
                return True
            used[digit] = False
        return False

    if place(0, 0):
        return dict(zip(letters, chosen))
    return None
