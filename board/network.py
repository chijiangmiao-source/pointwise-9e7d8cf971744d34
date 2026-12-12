from collections import deque
from .wires import terminal


def connections(rows):
    links = [[] for _ in range(256)]
    for number, left, right in rows:
        links[left].append((number, right))
        links[right].append((number, left))
    return links


def locate(rows, start, end, removed=None):
    terminal(start)
    terminal(end)
    links = connections(rows)
    queue = deque([start])
    back = {start: None}
    while queue and end not in back:
        current = queue.popleft()
        for line, other in links[current]:
            if line != removed and other not in back:
                back[other] = (current, line)
                queue.append(other)
    if end not in back:
        return None
    path = []
    current = end
    while current != start:
        current, line = back[current]
        path.append(line)
    return path[::-1]
