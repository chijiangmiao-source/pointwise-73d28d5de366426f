import os
from .capture import Capture
from .device import Device
from .folding import Fold
from .homes import Homes
from .journal import Journal
from .media import open_image
from .recovery import recover


class Volume:
    def __init__(self, directory, observer=None, hook=None):
        self.fd = open_image(directory)
        try:
            device = Device(self.fd, observer, hook)
            homes = Homes(device)
            journal = Journal(device)
            self.catalog = recover(homes, journal)
            self.capture = Capture(self.catalog, journal)
            self.fold = Fold(self.catalog, journal, homes)
        except BaseException:
            os.close(self.fd)
            raise

    def record(self, key, wave):
        self.capture.record(key, wave)

    def compact(self):
        self.fold.step()

    def point(self):
        return self.catalog.point()

    def close(self):
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
