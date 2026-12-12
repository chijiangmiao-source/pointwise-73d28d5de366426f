import os
from threading import Lock
from .layout import CAPACITY, PAGE
from .transfer import read_exact, write_exact


class Device:
    def __init__(self, fd, observer=None, hook=None):
        self.fd = fd
        self.observer = observer
        self.hook = hook
        self.io = Lock()

    def _offset(self, page):
        if not 0 <= page < CAPACITY // PAGE:
            raise ValueError('盘地址越界')
        return page * PAGE

    def read(self, page):
        return read_exact(self.fd, self._offset(page), PAGE)

    def write(self, page, data, operation):
        start = self._offset(page)
        if len(data) != PAGE:
            raise ValueError('盘页大小错误')
        half = PAGE // 2
        for delta, event in ((0, 'half'), (half, 'durable')):
            with self.io:
                write_exact(self.fd, start + delta, data[delta:delta + half], self.observer)
                os.fsync(self.fd)
            if self.hook is not None:
                self.hook(operation, event)
