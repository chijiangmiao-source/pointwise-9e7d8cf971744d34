import struct


START = struct.Struct('>BH')
STEP = struct.Struct('>QB')


def encode(walks):
    body = bytearray()
    count = 0
    for root, steps in walks:
        body.extend(START.pack(root, len(steps)))
        for number, stop in steps:
            body.extend(STEP.pack(number, stop))
        count += 1
    return count, bytes(body)


def decode(count, body):
    offset = 0
    result = []
    for _ in range(count):
        if offset + START.size > len(body):
            raise ValueError('missing walk')
        root, length = START.unpack_from(body, offset)
        offset += START.size
        end = offset + length * STEP.size
        if end > len(body):
            raise ValueError('short walk')
        result.append((root, list(STEP.iter_unpack(body[offset:end]))))
        offset = end
    if offset != len(body):
        raise ValueError('unclaimed walk bytes')
    return result
