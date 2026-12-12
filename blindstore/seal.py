import hashlib
import struct
from typing import NamedTuple
from .layout import KEYS, PAGE


class Record(NamedTuple):
    serial: int
    key: int
    slot: int


_HEADER = struct.Struct('<4sQH32s')
EMPTY = bytes(PAGE)


def encode(record, wave):
    head = _HEADER.pack(b'BV01', record.serial, record.key, hashlib.sha256(wave).digest())
    return head + bytes(PAGE - 2 * len(head)) + head


def inspect(page, slot):
    head = page[:_HEADER.size]
    if head != page[-_HEADER.size:]:
        return None
    magic, serial, key, digest = _HEADER.unpack(head)
    if magic != b'BV01' or not serial or key >= KEYS:
        return None
    return Record(serial, key, slot), digest
