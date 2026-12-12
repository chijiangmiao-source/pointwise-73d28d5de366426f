from threading import Event, Lock


class Gate:
    def __init__(self, operation, moment):
        self.target = (operation, moment)
        self.reached = Event()
        self.resume = Event()
        self._lock = Lock()
        self._armed = True

    def __call__(self, operation, moment):
        with self._lock:
            if not self._armed or (operation, moment) != self.target:
                return
            self._armed = False
        self.reached.set()
        self.resume.wait()
