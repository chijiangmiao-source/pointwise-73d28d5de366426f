import os


def read_exact(fd, offset, size):
    data = bytearray()
    while len(data) < size:
        part = os.pread(fd, size - len(data), offset + len(data))
        if not part:
            raise OSError('卷盘提前结束')
        data.extend(part)
    return bytes(data)


def write_exact(fd, offset, data, observed):
    left = memoryview(data)
    while left:
        count = os.pwrite(fd, left, offset)
        if count <= 0:
            raise OSError('卷盘未写入')
        if observed is not None:
            observed(offset, count)
        offset += count
        left = left[count:]
