from __future__ import annotations


class Failure(Exception):
    """The declared failure: raise it, with any message."""


class CircularBuffer:
    def __init__(self, capacity: int) -> None:
        self.slots = [0] * capacity
        self.oldest = 0
        self.used = 0

    def read(self) -> int:
        if self.used == 0:
            raise Failure("the buffer is empty")
        item = self.slots[self.oldest]
        self.oldest = (self.oldest + 1) % len(self.slots)
        self.used -= 1
        return item

    def write(self, item: int) -> None:
        if self.used == len(self.slots):
            raise Failure("the buffer is full")
        self.slots[(self.oldest + self.used) % len(self.slots)] = item
        self.used += 1

    def overwrite(self, item: int) -> None:
        if self.used == len(self.slots):
            self.read()
        self.write(item)

    def clear(self) -> None:
        self.used = 0
