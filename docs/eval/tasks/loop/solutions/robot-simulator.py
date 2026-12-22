from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Position:
    x: int
    y: int


@dataclass
class Robot:
    position: Position
    direction: str


CLOCKWISE = ["north", "east", "south", "west"]
STEP = {"north": (0, 1), "east": (1, 0), "south": (0, -1), "west": (-1, 0)}


def create(position: Position, direction: str) -> Robot:
    return Robot(position, direction)


def move_robot(position: Position, direction: str, instructions: str) -> Robot:
    x, y = position.x, position.y
    for letter in instructions:
        if letter == "A":
            dx, dy = STEP[direction]
            x, y = x + dx, y + dy
        else:
            turn = 1 if letter == "R" else -1
            direction = CLOCKWISE[(CLOCKWISE.index(direction) + turn) % 4]
    return Robot(Position(x, y), direction)
