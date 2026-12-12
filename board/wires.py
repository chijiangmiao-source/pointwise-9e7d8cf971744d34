from typing import NamedTuple


class Wire(NamedTuple):
    number: int
    left: int
    right: int


def terminal(value):
    if type(value) is not int or not 0 <= value < 256:
        raise ValueError('terminal outside panel')
    return value


def checked_batch(rows, existing):
    used = {wire.number for wire in existing}
    accepted = []
    for number, left, right in rows:
        terminal(left)
        terminal(right)
        if type(number) is not int or not 0 <= number < 1 << 64:
            raise ValueError('invalid wire number')
        if left == right or number in used:
            raise ValueError('invalid connection or repeated wire')
        used.add(number)
        if len(used) > 8192:
            raise ValueError('panel full')
        accepted.append(Wire(number, left, right))
    if not accepted:
        raise ValueError('empty batch')
    return tuple(accepted)
