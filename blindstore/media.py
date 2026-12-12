import os
from pathlib import Path
from .layout import CAPACITY, IMAGE


def open_image(directory):
    fd = os.open(Path(directory) / IMAGE, os.O_RDWR)
    if os.fstat(fd).st_size != CAPACITY:
        os.close(fd)
        raise ValueError('卷盘长度错误')
    return fd


def sync_directory(directory):
    fd = os.open(directory, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
