PAGE = 4096
KEYS = 256
CAPACITY = 4 * 1024 * 1024
SLOTS = (CAPACITY // PAGE - KEYS) // 2
IMAGE = 'volume.bin'


def key_index(key):
    if type(key) is not int or not 0 <= key < KEYS:
        raise ValueError('样位越界')
    return key


def journal_page(slot):
    if not 0 <= slot < SLOTS:
        raise ValueError('日志槽越界')
    return KEYS + 2 * slot
