"""Sparse routing plan carried on the inspection card.

The card cannot hold every wire of a full shift, yet the reader must answer
routes for *any* pair of terminals, including after one chosen wire is pulled.
A spanning forest is not enough: it drops redundant wires, so pulling the one
wire left between two terminals would look like an open circuit even though
another parallel path exists.

Instead we keep a sparse subgraph that preserves connectivity under removal of
any single wire:

* every DFS tree edge is kept;
* every bridge stays (it is the only link across its cut);
* every non-bridge tree edge also keeps one back edge that covers it, so the
  edge lies on a cycle and is not a bridge in the plan.

A connected graph with no bridges stays connected after any one edge is
removed, so the plan answers exactly the same reachability questions as the
full wiring for a single pulled wire.  A spanning forest has at most
``terminals - 1`` tree edges and therefore at most as many cover edges, which
bounds the plan to ``2 * (terminals - 1)`` wires and keeps within the card.
"""

from .wires import Wire


TERMINALS = 256
MAX_PLAN = 2 * (TERMINALS - 1)


def spanning(rows):
    """Return a deterministic sparse wire set preserving single-cut routing."""
    adjacency = [[] for _ in range(TERMINALS)]
    edges = []
    for number, left, right in rows:
        edge = len(edges)
        edges.append(Wire(number, left, right))
        adjacency[left].append((right, edge))
        adjacency[right].append((left, edge))

    discovery = [-1] * TERMINALS
    low = [0] * TERMINALS
    parent = [-1] * TERMINALS
    parent_edge = [-1] * TERMINALS
    cover = [-1] * TERMINALS
    clock = [0]

    def search(at):
        discovery[at] = low[at] = clock[0]
        clock[0] += 1
        for other, edge in adjacency[at]:
            if edge == parent_edge[at]:
                continue
            if discovery[other] == -1:
                parent[other] = at
                parent_edge[other] = edge
                search(other)
                if low[other] < low[at]:
                    low[at] = low[other]
                    cover[at] = cover[other]
            elif discovery[other] < discovery[at]:
                if discovery[other] < low[at]:
                    low[at] = discovery[other]
                    cover[at] = edge

    for root in range(TERMINALS):
        if adjacency[root] and discovery[root] == -1:
            search(root)

    chosen = set()
    for vertex in range(TERMINALS):
        edge = parent_edge[vertex]
        if edge == -1:
            continue
        chosen.add(edge)
        if low[vertex] <= discovery[parent[vertex]]:
            # Non-bridge tree edge: keep the back edge that covers it.
            back = cover[vertex]
            if back == -1:
                raise AssertionError('uncovered tree edge cannot be bridgeless')
            chosen.add(back)

    if len(chosen) > MAX_PLAN:
        raise AssertionError('routing plan exceeds its proven bound')
    return tuple(edges[edge] for edge in sorted(chosen))
