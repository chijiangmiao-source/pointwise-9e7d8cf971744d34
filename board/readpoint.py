from dataclasses import dataclass
from .network import locate


@dataclass(frozen=True)
class ReadPoint:
    revision: int
    rows: tuple

    def route(self, start, end, removed=None):
        return locate(self.rows, start, end, removed)

    def advance(self, revision, rows):
        if revision != self.revision + 1:
            raise ValueError('nonconsecutive station revision')
        return ReadPoint(revision, self.rows + tuple(rows))
