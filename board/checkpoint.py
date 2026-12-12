from .framing import frame, read_frame
from .records import decode, encode
from .readpoint import ReadPoint


MAGIC = b'PANEL01\n'


def write_book(stream, point):
    stream.write(MAGIC)
    stream.write(frame(encode(point.revision, point.rows)))


def read_book(stream):
    if stream.read(len(MAGIC)) != MAGIC:
        raise ValueError('unknown station checkpoint')
    data = read_frame(stream)
    if data is None:
        raise ValueError('missing checkpoint records')
    revision, rows = decode(data)
    return ReadPoint(revision, rows)
