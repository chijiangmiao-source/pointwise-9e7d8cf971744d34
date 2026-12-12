import struct
import zlib
from . import walks


CAPACITY = 6144
PAGE = 512
HEADER = struct.Struct('>4sQIH')
CHECK = struct.Struct('>I')


def pack(revision, itineraries):
    count, payload = walks.encode(itineraries)
    body = HEADER.pack(b'CC01', revision, len(payload), count) + payload
    data = body + CHECK.pack(zlib.crc32(body))
    length = (len(data) + PAGE - 1) // PAGE * PAGE
    if length > CAPACITY:
        raise ValueError('inspection card is full')
    return data.ljust(length, b'\x00')


def unpack(data):
    if not 0 < len(data) <= CAPACITY or len(data) % PAGE:
        raise ValueError('invalid card size')
    magic, revision, size, count = HEADER.unpack_from(data)
    end = HEADER.size + size
    if magic != b'CC01' or end + CHECK.size > len(data):
        raise ValueError('invalid card header')
    if CHECK.unpack_from(data, end)[0] != zlib.crc32(data[:end]):
        raise ValueError('card checksum mismatch')
    return revision, walks.decode(count, data[HEADER.size:end])
