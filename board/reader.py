from .card import unpack
from .trail import between, line_sequence
from .wires import terminal


class Reader:
    def __init__(self, card):
        self.revision, self.walks = unpack(card)

    def route(self, start, end, removed=None):
        terminal(start)
        terminal(end)
        if start == end:
            return []
        for root, steps in self.walks:
            section = between(root, steps, start, end)
            if section is not None:
                numbers = line_sequence(start, section)
                return None if removed in numbers else numbers
        return None
