from .card import pack
from .plan import spanning


def issue(point):
    return pack(point.revision, spanning(point.rows))
