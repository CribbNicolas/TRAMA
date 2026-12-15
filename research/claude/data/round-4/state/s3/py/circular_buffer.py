class BufferFullError(Exception):
    pass


class BufferEmptyError(Exception):
    pass


class CircularBuffer:
    def __init__(self, capacity):
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self._data = [None] * capacity
        self._capacity = capacity
        self._start = 0  # index of the oldest element
        self._size = 0

    def is_full(self):
        return self._size == self._capacity

    def is_empty(self):
        return self._size == 0

    def write(self, value):
        if self.is_full():
            raise BufferFullError()
        self._data[(self._start + self._size) % self._capacity] = value
        self._size += 1

    def overwrite(self, value):
        if self.is_full():
            self._data[self._start] = value
            self._start = (self._start + 1) % self._capacity
        else:
            self.write(value)

    def read(self):
        if self.is_empty():
            raise BufferEmptyError()
        value = self._data[self._start]
        self._data[self._start] = None
        self._start = (self._start + 1) % self._capacity
        self._size -= 1
        return value

    def clear(self):
        self._data = [None] * self._capacity
        self._start = 0
        self._size = 0


def run(capacity, operations):
    buf = CircularBuffer(capacity)
    results = []
    for name, arg in operations:
        try:
            if name == "write":
                buf.write(arg)
                results.append("ok")
            elif name == "overwrite":
                buf.overwrite(arg)
                results.append("ok")
            elif name == "read":
                results.append(str(buf.read()))
            elif name == "clear":
                buf.clear()
                results.append("ok")
            else:
                results.append("error")
        except (BufferFullError, BufferEmptyError):
            results.append("error")
    return results
