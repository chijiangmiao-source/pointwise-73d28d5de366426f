import struct
from .layout import PAGE


def freeze(wave):
    raw = bytes(wave)
    if len(raw) != PAGE:
        raise ValueError('每条波形须装满一页')
    return raw


def span(raw):
    samples = struct.unpack('<2048h', raw)
    return max(samples) - min(samples)
