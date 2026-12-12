from tempfile import TemporaryDirectory
from . import Volume, initialize
from .audit import differences, written
from .samples import NEW, initial
from .trace import Trace


def history(key):
    with TemporaryDirectory() as root:
        initialize(root, initial())
        trace = Trace()
        with Volume(root, trace) as vol:
            vol.record(key, NEW)
            cut = trace.mark()
            vol.compact()
        with Volume(root, trace) as reopened:
            if reopened.point().read(key) != (NEW, 21):
                raise AssertionError('单拍补采读回有误')
        return trace.since()[:cut], trace.since(cut)


def compare():
    left = history(37)
    right = history(91)
    total = 0
    for label, a, b in zip(('签收', '整理及重开'), left, right):
        count, first = differences(a, b)
        total += count
        print(f'{label} 写迹差异={count} 首处={first} 写量={written(a)}/{written(b)}')
    return total


def main():
    count = compare()
    if count:
        print(f'BLIND_TRACE_DIFF mismatches={count}')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
