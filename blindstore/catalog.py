from collections import deque
from threading import RLock
from .seal import Record
from .slots import SlotPool
from .view import Point


class Catalog:
    def __init__(self, rows, live):
        self.lock = RLock()
        self.rows = rows
        self.live = deque(live)
        self.pool = SlotPool(live)
        self.serial = max((r.serial for r in live), default=0)

    def reserve(self, key):
        with self.lock:
            self.serial += 1
            return Record(self.serial, key, self.pool.take(key))

    def publish(self, record, wave):
        with self.lock:
            self.rows[record.key] = wave
            self.live.append(record)

    def oldest(self):
        with self.lock:
            return self.live[0] if self.live else None

    def release(self, record):
        with self.lock:
            if self.live[0] != record:
                raise RuntimeError('整理对象已变')
            self.live.popleft()
            self.pool.release(record.slot)

    def point(self):
        with self.lock:
            return Point(self.rows)
