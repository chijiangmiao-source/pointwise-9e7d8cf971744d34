from pathlib import Path
from .compaction import Compaction
from .exchange import Exchange
from .journal import Journal
from .recovery import resume
from .registration import Registration


class Station:
    def __init__(self, directory):
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        journal = Journal(directory)
        self.exchange = Exchange(directory)
        self.book = Registration(journal, resume(self.exchange, journal))
        self.shift = Compaction(self.book, self.exchange)

    def accept(self, rows):
        return self.book.accept(rows)

    def point(self):
        return self.book.snapshot()

    def compact(self, hook=None):
        return self.shift.run(hook)

    def issue(self):
        return self.exchange.current()[1]
