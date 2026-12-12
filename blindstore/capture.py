from threading import Lock
from .layout import key_index
from .waveform import freeze


class Capture:
    def __init__(self, catalog, journal):
        self.catalog = catalog
        self.journal = journal
        self.writer = Lock()

    def record(self, key, wave):
        key_index(key)
        wave = freeze(wave)
        with self.writer:
            record = self.catalog.reserve(key)
            self.journal.append(record, wave)
            self.catalog.publish(record, wave)
