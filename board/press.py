from .card import pack
from .network import connections


def survey(rows):
    links = connections(rows)
    visited = set()
    for root, neighbors in enumerate(links):
        if not neighbors or root in visited:
            continue
        visited.add(root)
        steps = []

        def visit(at):
            for number, other in links[at]:
                if other in visited:
                    continue
                visited.add(other)
                steps.append((number, other))
                visit(other)
                steps.append((number, at))

        visit(root)
        yield root, steps


def issue(point):
    return pack(point.revision, survey(point.rows))
