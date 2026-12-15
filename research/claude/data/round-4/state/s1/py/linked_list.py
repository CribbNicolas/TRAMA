"""Doubly linked list (train route)."""


class _Node:
    __slots__ = ("value", "prev", "next")

    def __init__(self, value):
        self.value = value
        self.prev = None
        self.next = None


class LinkedList:
    def __init__(self):
        self._head = None
        self._tail = None
        self._len = 0

    def __len__(self):
        return self._len

    def push(self, value):
        node = _Node(value)
        node.prev = self._tail
        if self._tail is None:
            self._head = node
        else:
            self._tail.next = node
        self._tail = node
        self._len += 1

    def unshift(self, value):
        node = _Node(value)
        node.next = self._head
        if self._head is None:
            self._tail = node
        else:
            self._head.prev = node
        self._head = node
        self._len += 1

    def _unlink(self, node):
        if node.prev is None:
            self._head = node.next
        else:
            node.prev.next = node.next
        if node.next is None:
            self._tail = node.prev
        else:
            node.next.prev = node.prev
        node.prev = node.next = None
        self._len -= 1
        return node.value

    def pop(self):
        if self._tail is None:
            raise IndexError("empty list")
        return self._unlink(self._tail)

    def shift(self):
        if self._head is None:
            raise IndexError("empty list")
        return self._unlink(self._head)

    def delete(self, value):
        node = self._head
        while node is not None:
            if node.value == value:
                self._unlink(node)
                return True
            node = node.next
        return False


def run(operations):
    lst = LinkedList()
    out = []
    for name, arg in operations:
        if name == "push":
            lst.push(arg)
            out.append("ok")
        elif name == "unshift":
            lst.unshift(arg)
            out.append("ok")
        elif name == "pop":
            out.append(str(lst.pop()) if len(lst) else "error")
        elif name == "shift":
            out.append(str(lst.shift()) if len(lst) else "error")
        elif name == "delete":
            lst.delete(arg)
            out.append("ok")
        elif name == "count":
            out.append(str(len(lst)))
        else:
            out.append("error")
    return out
