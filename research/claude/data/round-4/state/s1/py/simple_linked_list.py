"""Singly linked list (music player prototype)."""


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
            raise IndexError("empty list")
        node = self._head
        self._head = node.next
        self._len -= 1
        return node.value

    def peek(self):
        if self._head is None:
            raise IndexError("empty list")
        return self._head.value

    def __iter__(self):
        node = self._head
        while node is not None:
            yield node.value
            node = node.next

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
    out = []
    for name, arg in operations:
        if name == "push":
            lst.push(arg)
            out.append("ok")
        elif name == "pop":
            out.append(str(lst.pop()) if len(lst) else "error")
        elif name == "peek":
            out.append(str(lst.peek()) if len(lst) else "error")
        elif name == "count":
            out.append(str(len(lst)))
        elif name == "to_list":
            out.append(_fmt_list(lst))
        elif name == "reverse":
            lst.reverse()
            out.append("ok")
        else:
            out.append("error")
    return out
