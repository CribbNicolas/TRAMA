from __future__ import annotations


class Failure(Exception):
    """The declared failure: raise it, with any message."""


class BowlingGame:
    def __init__(self) -> None:
        self.frames: list[list[int]] = [[]]

    def complete(self) -> bool:
        if len(self.frames) < 10:
            return False
        last = self.frames[9]
        return len(last) == (3 if sum(last[:2]) >= 10 else 2)

    def roll(self, pins: int) -> None:
        if self.complete():
            raise Failure("the game is over")
        frame = self.frames[-1]
        standing = 10
        for down in frame:
            standing = standing - down or 10
        if not 0 <= pins <= standing:
            raise Failure("not that many pins are standing")
        frame.append(pins)
        if len(self.frames) < 10 and (len(frame) == 2 or pins == 10):
            self.frames.append([])

    def score(self) -> int:
        if not self.complete():
            raise Failure("the game is not complete")
        rolls = [pins for frame in self.frames for pins in frame]
        total, at = 0, 0
        for frame in self.frames[:9]:
            total += sum(rolls[at:at + (3 if sum(frame) == 10 else 2)])
            at += len(frame)
        return total + sum(self.frames[9])
