from collections import deque

from .card import unpack
from .wires import terminal


class Reader:
    def __init__(self, card):
        self.revision, self.plan = unpack(card)
        self.links = [[] for _ in range(256)]
        for number, left, right in self.plan:
            self.links[left].append((number, right))
            self.links[right].append((number, left))

    def route(self, start, end, removed=None):
        terminal(start)
        terminal(end)
        if start == end:
            return []
        back = {start: None}
        queue = deque([start])
        while queue:
            current = queue.popleft()
            if current == end:
                break
            for number, other in self.links[current]:
                if number == removed or other in back:
                    continue
                back[other] = (current, number)
                queue.append(other)
        if end not in back:
            return None
        path = []
        current = end
        while current != start:
            current, number = back[current]
            path.append(number)
        return path[::-1]
