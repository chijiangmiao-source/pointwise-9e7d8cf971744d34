from .card import CAPACITY
from .cardpages import write_card
from .checkpoint import read_book, write_book
from .durable import install
from .press import issue
from .reader import Reader
from .readpoint import ReadPoint


class Exchange:
    def __init__(self, directory):
        self.path = directory / 'handover.run'

    def current(self):
        try:
            stream = self.path.open('rb')
        except FileNotFoundError:
            empty = ReadPoint(0, ())
            return empty, issue(empty)
        with stream:
            point = read_book(stream)
            card = stream.read(CAPACITY + 1)
        if len(card) > CAPACITY or Reader(card).revision != point.revision:
            raise ValueError('card does not belong to station checkpoint')
        return point, card

    def publish(self, point, card, hook):
        staged = self.path.with_suffix('.writing')
        with staged.open('wb') as stream:
            write_book(stream, point)
            write_card(stream, card, hook)
        install(staged, self.path)
        if hook is not None:
            hook('settled')
