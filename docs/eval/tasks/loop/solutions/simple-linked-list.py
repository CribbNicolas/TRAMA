from __future__ import annotations


class Failure(Exception):
    """The declared failure: raise it, with any message."""


class SimpleLinkedList:
    def __init__(self, initial_values: list[int]) -> None:
        self.head: tuple | None = None
        self.size = 0
        for value in initial_values:
            self.push(value)

    def push(self, value: int) -> None:
        self.head = (value, self.head)
        self.size += 1

    def pop(self) -> int:
        value = self.peek()
        self.head = self.head[1]
        self.size -= 1
        return value

    def peek(self) -> int:
        if self.head is None:
            raise Failure("the list is empty")
        return self.head[0]

    def count(self) -> int:
        return self.size

    def to_list(self) -> list[int]:
        values, node = [], self.head
        while node is not None:
            values.append(node[0])
            node = node[1]
        return values

    def reverse(self) -> None:
        values = self.to_list()
        self.head, self.size = None, 0
        for value in values:
            self.push(value)
