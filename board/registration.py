from threading import RLock
from .wires import checked_batch


class Registration:
    def __init__(self, journal, point):
        self.journal = journal
        self.current = point
        self.lock = RLock()

    def accept(self, rows):
        with self.lock:
            additions = checked_batch(rows, self.current.rows)
            following = self.current.advance(self.current.revision + 1, additions)
            self.journal.append(following.revision, additions)
            self.current = following
            return following.revision

    def snapshot(self):
        with self.lock:
            return self.current

    def checkpointed(self, revision):
        with self.lock:
            self.journal.retire(revision)
