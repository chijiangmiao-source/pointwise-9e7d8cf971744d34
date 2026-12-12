from threading import Lock
from .press import issue


class Compaction:
    def __init__(self, registration, exchange):
        self.registration = registration
        self.exchange = exchange
        self.writer = Lock()

    def run(self, hook):
        with self.writer:
            point = self.registration.snapshot()
            card = issue(point)
            self.exchange.publish(point, card, hook)
            self.registration.checkpointed(point.revision)
            return point.revision
