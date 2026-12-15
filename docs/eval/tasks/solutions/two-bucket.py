from __future__ import annotations

from dataclasses import dataclass


class Failure(Exception):
    """The declared failure: raise it, with any message."""


@dataclass
class Measure:
    moves: int
    goal_bucket: str
    other_bucket: int


def measure(bucket_one: int, bucket_two: int, goal: int, start_bucket: str) -> Measure:
    from collections import deque
    sizes = (bucket_one, bucket_two)
    first = 0 if start_bucket == "one" else 1
    start = (bucket_one, 0) if first == 0 else (0, bucket_two)
    forbidden = (0, bucket_two) if first == 0 else (bucket_one, 0)
    queue, seen = deque([(start, 1)]), {start}
    while queue:
        (a, b), moves = queue.popleft()
        if a == goal:
            return Measure(moves=moves, goal_bucket="one", other_bucket=b)
        if b == goal:
            return Measure(moves=moves, goal_bucket="two", other_bucket=a)
        pour_ab = min(a, sizes[1] - b)
        pour_ba = min(b, sizes[0] - a)
        for state in [(sizes[0], b), (a, sizes[1]), (0, b), (a, 0), (a - pour_ab, b + pour_ab), (a + pour_ba, b - pour_ba)]:
            if state not in seen and state != forbidden:
                seen.add(state)
                queue.append((state, moves + 1))
    raise Failure("impossible")
