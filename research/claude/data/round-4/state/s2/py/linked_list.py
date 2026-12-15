"""Doubly linked list of station numbers (train route)."""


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
        if self._tail is None:
            self._head = self._tail = node
        else:
            node.prev = self._tail
            self._tail.next = node
            self._tail = node
        self._len += 1

    def unshift(self, value):
        node = _Node(value)
        if self._head is None:
            self._head = self._tail = node
        else:
            node.next = self._head
            self._head.prev = node
            self._head = node
        self._len += 1

    def pop(self):
        if self._tail is None:
            raise IndexError("list is empty")
        node = self._tail
        self._unlink(node)
        return node.value

    def shift(self):
        if self._head is None:
            raise IndexError("list is empty")
        node = self._head
        self._unlink(node)
        return node.value

    def delete(self, value):
        node = self._head
        while node is not None:
            if node.value == value:
                self._unlink(node)
                return True
            node = node.next
        return False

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


def run(operations):
    lst = LinkedList()
    results = []
    for name, arg in operations:
        try:
            if name == "push":
                lst.push(arg)
                results.append("ok")
            elif name == "pop":
                results.append(str(lst.pop()))
            elif name == "unshift":
                lst.unshift(arg)
                results.append("ok")
            elif name == "shift":
                results.append(str(lst.shift()))
            elif name == "delete":
                lst.delete(arg)
                results.append("ok")
            elif name == "count":
                results.append(str(len(lst)))
            else:
                results.append("error")
        except IndexError:
            results.append("error")
    return results
