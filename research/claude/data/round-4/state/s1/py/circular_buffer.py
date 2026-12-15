"""Fixed-capacity circular buffer."""


class BufferFullError(Exception):
    pass


class BufferEmptyError(Exception):
    pass


class CircularBuffer:
    def __init__(self, capacity):
        self._capacity = max(0, int(capacity))
        self._data = [None] * self._capacity
        self._start = 0  # index of oldest element
        self._len = 0

    def is_full(self):
        return self._len == self._capacity

    def write(self, value):
        if self.is_full():
            raise BufferFullError()
        self._data[(self._start + self._len) % self._capacity] = value
        self._len += 1

    def overwrite(self, value):
        if self._capacity == 0:
            raise BufferFullError()
        if self.is_full():
            self._data[self._start] = value
            self._start = (self._start + 1) % self._capacity
        else:
            self.write(value)

    def read(self):
        if self._len == 0:
            raise BufferEmptyError()
        value = self._data[self._start]
        self._data[self._start] = None
        self._start = (self._start + 1) % self._capacity
        self._len -= 1
        return value

    def clear(self):
        self._data = [None] * self._capacity
        self._start = 0
        self._len = 0


def run(capacity, operations):
    buf = CircularBuffer(capacity)
    out = []
    for name, arg in operations:
        try:
            if name == "write":
                buf.write(arg)
                out.append("ok")
            elif name == "overwrite":
                buf.overwrite(arg)
                out.append("ok")
            elif name == "read":
                out.append(str(buf.read()))
            elif name == "clear":
                buf.clear()
                out.append("ok")
            else:
                out.append("error")
        except (BufferFullError, BufferEmptyError):
            out.append("error")
    return out
