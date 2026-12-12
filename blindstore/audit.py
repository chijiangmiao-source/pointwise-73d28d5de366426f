from itertools import zip_longest


def written(trace):
    return sum(length for _, length in trace)


def differences(left, right):
    count = 0
    first = None
    for index, (a, b) in enumerate(zip_longest(left, right)):
        if a != b:
            if first is None:
                first = (index, a, b)
            count += 1
    return count, first
