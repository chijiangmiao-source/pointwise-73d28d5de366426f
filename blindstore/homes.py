from .layout import KEYS, key_index


class Homes:
    def __init__(self, device):
        self.device = device

    def read_volume(self):
        return [self.device.read(key) for key in range(KEYS)]

    def store(self, key, wave):
        self.device.write(key_index(key), wave, 'fold')
