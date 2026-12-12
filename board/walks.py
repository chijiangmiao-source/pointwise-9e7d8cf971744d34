import struct


HEADER = struct.Struct('>H')
EDGE = struct.Struct('>QBB')


def encode(plan):
    """Serialize the routing plan as (wire number, left, right) triples."""
    edges = list(plan)
    body = b''.join(EDGE.pack(*edge) for edge in edges)
    return len(edges), body


def decode(count, body):
    if len(body) != count * EDGE.size:
        raise ValueError('bad routing plan length')
    return [tuple(edge) for edge in EDGE.iter_unpack(body)]
