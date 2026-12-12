import struct
import zlib


HEADER = struct.Struct('>4sII')


def frame(payload):
    return HEADER.pack(b'WLOG', len(payload), zlib.crc32(payload)) + payload


def read_frame(stream, allow_tail=False):
    raw = stream.read(HEADER.size)
    if not raw:
        return None
    if len(raw) < HEADER.size and allow_tail:
        return None
    if len(raw) != HEADER.size:
        raise ValueError('short frame header')
    magic, length, checksum = HEADER.unpack(raw)
    if magic != b'WLOG' or length > 100000:
        raise ValueError('invalid frame header')
    data = stream.read(length)
    if len(data) < length and allow_tail:
        return None
    if len(data) != length or zlib.crc32(data) != checksum:
        raise ValueError('invalid complete frame')
    return data
