"""Singly linked list of song numbers (music player prototype)."""


class _Node:
    __slots__ = ("value", "next")

    def __init__(self, value, next_node=None):
        self.value = value
        self.next = next_node


class SimpleLinkedList:
    def __init__(self, values=()):
        self._head = None
        self._len = 0
        for v in values:
            self.push(v)

    def __len__(self):
        return self._len

    def push(self, value):
        self._head = _Node(value, self._head)
        self._len += 1

    def pop(self):
        if self._head is None:
            raise IndexError("list is empty")
        node = self._head
        self._head = node.next
        self._len -= 1
        return node.value

    def peek(self):
        if self._head is None:
            raise IndexError("list is empty")
        return self._head.value

    def to_list(self):
        out = []
        node = self._head
        while node is not None:
            out.append(node.value)
            node = node.next
        return out

    def reverse(self):
        prev = None
        node = self._head
        while node is not None:
            nxt = node.next
            node.next = prev
            prev = node
            node = nxt
        self._head = prev


def _fmt_list(items):
    return "[" + ",".join(str(x) for x in items) + "]"


def run(initial, operations):
    lst = SimpleLinkedList(initial)
    results = []
    for name, arg in operations:
        try:
            if name == "push":
                lst.push(arg)
                results.append("ok")
            elif name == "pop":
                results.append(str(lst.pop()))
            elif name == "peek":
                results.append(str(lst.peek()))
            elif name == "count":
                results.append(str(len(lst)))
            elif name == "to_list":
                results.append(_fmt_list(lst.to_list()))
            elif name == "reverse":
                lst.reverse()
                results.append("ok")
            else:
                results.append("error")
        except IndexError:
            results.append("error")
    return results
