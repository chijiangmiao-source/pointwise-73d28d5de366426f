from .layout import SLOTS


class SlotPool:
    def __init__(self, live):
        self.used = {record.slot for record in live}

    def take(self, key):
        for distance in range(SLOTS):
            slot = (key + distance) % SLOTS
            if slot not in self.used:
                self.used.add(slot)
                return slot
        raise BufferError('卷盘尚无空闲日志槽')

    def release(self, slot):
        self.used.remove(slot)
