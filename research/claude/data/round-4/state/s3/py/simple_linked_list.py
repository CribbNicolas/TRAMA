class _Node:
    __slots__ = ("value", "next")

    def __init__(self, value, next=None):
        self.value = value
        self.next = next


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
        if name == "push":
            lst.push(arg)
            results.append("ok")
        elif name == "pop":
            results.append(str(lst.pop()) if len(lst) else "error")
        elif name == "peek":
            results.append(str(lst.peek()) if len(lst) else "error")
        elif name == "count":
            results.append(str(len(lst)))
        elif name == "to_list":
            results.append(_fmt_list(lst.to_list()))
        elif name == "reverse":
            lst.reverse()
            results.append("ok")
        else:
            results.append("error")
    return results
