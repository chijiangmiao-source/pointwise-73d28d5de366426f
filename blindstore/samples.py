import struct
from .layout import KEYS, PAGE


def example(low, high):
    return struct.pack('<hh', low, high) + bytes(PAGE - 4)


OLD = example(-4, 7)
NEW = example(-8, 13)
NEXT = example(-17, 23)


def initial():
    return (OLD for _ in range(KEYS))
