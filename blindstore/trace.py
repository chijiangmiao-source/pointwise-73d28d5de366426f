from threading import Lock


class Trace:
    def __init__(self):
        self._writes = []
        self._lock = Lock()

    def __call__(self, address, size):
        with self._lock:
            self._writes.append((address, size))

    def mark(self):
        with self._lock:
            return len(self._writes)

    def since(self, mark=0):
        with self._lock:
            return tuple(self._writes[mark:])
