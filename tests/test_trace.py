import hashlib
import random
import struct
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from blindstore import Volume, initialize
from blindstore.audit import differences, written
from blindstore.incident import compare
from blindstore.layout import CAPACITY, KEYS, PAGE
from blindstore.trace import Trace


def sequence(root, fixed_key, seed):
    start = random.Random(108)
    rows = [start.randbytes(PAGE) for _ in range(KEYS)]
    initialize(root, rows)
    data = random.Random(seed)
    trace = Trace()
    ledger = []
    for block in range(8):
        with Volume(root, trace) as vol:
            for offset in range(256):
                tick = block * 256 + offset
                key = 37 if fixed_key else (tick * 73 + 91) % KEYS
                wave = data.randbytes(PAGE)
                rows[key] = wave
                vol.record(key, wave)
                vol.compact()
                point = vol.point()
                samples = struct.unpack('<2048h', wave)
                if point.read(key) != (wave, max(samples) - min(samples)):
                    raise AssertionError(f'第 {tick} 拍补采有误')
                if any(point.raw(k) != expected for k, expected in enumerate(rows)):
                    raise AssertionError(f'第 {tick} 拍有样位串版')
                mark = trace.mark()
                previous = ledger[-1] if ledger else 0
                if written(trace.since(previous)) > 32768:
                    raise AssertionError(f'第 {tick} 拍写量超额')
                ledger.append(mark)
                if sum(p.stat().st_size for p in Path(root).iterdir()) > CAPACITY:
                    raise AssertionError('盘量超额')
    with Volume(root, trace) as reopened:
        p = reopened.point()
        if any(p.raw(k) != expected for k, expected in enumerate(rows)):
            raise AssertionError('循环使用后冷开读回有误')
    if written(trace.since(ledger[-2])) > 32768:
        raise AssertionError('末拍含重开写量超额')
    return ledger, trace.since()


class BlindTrace(unittest.TestCase):
    def test_one_tick(self):
        self.assertEqual(compare(), 0)

    def test_repeated_use(self):
        with TemporaryDirectory() as parent:
            root = Path(parent)
            first = sequence(root / 'a', True, 701)
            for name, fixed, seed in [('b', False, 701), ('c', True, 729)]:
                with self.subTest(history=name):
                    other = sequence(root / name, fixed, seed)
                    self.assertEqual(differences(first[0], other[0]), (0, None))
                    self.assertEqual(differences(first[1], other[1]), (0, None))
