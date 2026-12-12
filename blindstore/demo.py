from .audit import differences
from .incident import compare
from .interruption import run_case
from .samples import NEW, OLD


def main():
    compare()
    cases = [('confirm', 'half', '确认半页'), ('confirm', 'durable', '确认落盘未回执'), ('fold', 'half', '整理半页且后续已签收')]
    for op, moment, label in cases:
        before, after, cold, left = run_case(op, moment, 37)
        _, _, _, right = run_case(op, moment, 91)
        if op == 'fold':
            print(f'整理停顿 旧点={before[1]} 新点={after[1]} 整页匹配={before[0] == OLD and after[0] == NEW}')
        wanted = OLD if (op, moment) == ('confirm', 'half') else NEW
        print(f'{label} 强停重开峰峰值={cold[1]} 整页匹配={cold[0] == wanted}')
        count, first = differences(left, right)
        print(f'含续办的写迹差异={count} 首处={first}')


if __name__ == '__main__':
    main()
