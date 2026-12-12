import struct
from .wires import Wire


HEADER = struct.Struct('>QH')
WIRE = struct.Struct('>QBB')


def encode(revision, rows):
    return HEADER.pack(revision, len(rows)) + b''.join(WIRE.pack(*row) for row in rows)


def decode(data):
    if len(data) < HEADER.size:
        raise ValueError('short wiring record')
    revision, count = HEADER.unpack_from(data)
    if count > 8192 or len(data) != HEADER.size + count * WIRE.size:
        raise ValueError('bad wiring record length')
    return revision, tuple(Wire(*row) for row in WIRE.iter_unpack(data[HEADER.size:]))
