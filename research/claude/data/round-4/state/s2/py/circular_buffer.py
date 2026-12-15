"""Fixed-capacity circular buffer."""


class BufferFullError(Exception):
    pass


class BufferEmptyError(Exception):
    pass


class CircularBuffer:
    def __init__(self, capacity):
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self._data = [None] * capacity
        self._start = 0  # index of the oldest element
        self._size = 0

    @property
    def capacity(self):
        return len(self._data)

    def is_full(self):
        return self._size == self.capacity

    def read(self):
        if self._size == 0:
            raise BufferEmptyError("buffer is empty")
        value = self._data[self._start]
        self._data[self._start] = None
        self._start = (self._start + 1) % self.capacity
        self._size -= 1
        return value

    def write(self, value):
        if self.is_full():
            raise BufferFullError("buffer is full")
        end = (self._start + self._size) % self.capacity
        self._data[end] = value
        self._size += 1

    def overwrite(self, value):
        if self.is_full():
            self._data[self._start] = value
            self._start = (self._start + 1) % self.capacity
        else:
            self.write(value)

    def clear(self):
        self._data = [None] * self.capacity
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
