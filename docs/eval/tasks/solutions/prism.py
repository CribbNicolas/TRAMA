from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Start:
    x: float
    y: float
    angle: float


@dataclass
class Prism:
    id: int
    x: float
    y: float
    angle: float


@dataclass
class Hits:
    sequence: list[int]


import math


def find_sequence(start: Start, prisms: list[Prism]) -> Hits:
    x, y, angle = start.x, start.y, start.angle
    sequence: list[int] = []
    current = None
    for _ in range(10 * len(prisms) + 10):
        dx, dy = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        best = None
        for prism in prisms:
            if prism is current:
                continue
            px, py = prism.x - x, prism.y - y
            along = px * dx + py * dy
            across = px * dy - py * dx
            if along > 1e-9 and abs(across) <= 1e-6 * max(1.0, along) * 1000:
                if best is None or along < best[0]:
                    best = (along, prism)
        if best is None:
            break
        current = best[1]
        sequence.append(current.id)
        x, y, angle = current.x, current.y, angle + current.angle
    return Hits(sequence=sequence)
