from .card import CAPACITY, PAGE
from .durable import sync_file


def write_card(stream, card, hook):
    if not 0 < len(card) <= CAPACITY:
        raise ValueError('card capacity exceeded')
    middle = min(len(card), PAGE // 2)
    stream.write(card[:middle])
    sync_file(stream)
    if hook is not None:
        hook('half')
    stream.write(card[middle:])
    sync_file(stream)
