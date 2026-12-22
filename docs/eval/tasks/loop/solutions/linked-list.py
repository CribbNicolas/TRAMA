from __future__ import annotations


class Node:
    def __init__(self, value: int) -> None:
        self.value = value
        self.before: Node = self
        self.after: Node = self


class LinkedList:
    def __init__(self) -> None:
        self.ring = Node(0)
        self.size = 0

    def insert(self, value: int, before: Node, after: Node) -> None:
        node = Node(value)
        node.before, node.after = before, after
        before.after = after.before = node
        self.size += 1

    def take(self, node: Node) -> int:
        node.before.after, node.after.before = node.after, node.before
        self.size -= 1
        return node.value

    def push(self, value: int) -> None:
        self.insert(value, self.ring.before, self.ring)

    def pop(self) -> int:
        return self.take(self.ring.before)

    def shift(self) -> int:
        return self.take(self.ring.after)

    def unshift(self, value: int) -> None:
        self.insert(value, self.ring, self.ring.after)

    def delete_value(self, value: int) -> None:
        node = self.ring.after
        while node is not self.ring:
            if node.value == value:
                self.take(node)
                return
            node = node.after

    def count(self) -> int:
        return self.size
