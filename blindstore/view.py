from .layout import key_index
from .waveform import span


class Point:
    def __init__(self, rows):
        self._rows = tuple(rows)

    def raw(self, key):
        return self._rows[key_index(key)]

    def read(self, key):
        wave = self.raw(key)
        return wave, span(wave)
