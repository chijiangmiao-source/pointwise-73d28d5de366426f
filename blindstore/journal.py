import hashlib
from .layout import SLOTS, journal_page
from .seal import EMPTY, encode, inspect


class Journal:
    def __init__(self, device):
        self.device = device

    def append(self, record, wave):
        page = journal_page(record.slot)
        self.device.write(page, wave, 'capture')
        self.device.write(page + 1, encode(record, wave), 'confirm')

    def load(self, record):
        return self.device.read(journal_page(record.slot))

    def retire(self, record):
        self.device.write(journal_page(record.slot) + 1, EMPTY, 'retire')

    def scan(self):
        for slot in range(SLOTS):
            entry = inspect(self.device.read(journal_page(slot) + 1), slot)
            if entry is None:
                continue
            record, digest = entry
            wave = self.load(record)
            if hashlib.sha256(wave).digest() != digest:
                raise OSError('已确认的波形损坏')
            yield record, wave
