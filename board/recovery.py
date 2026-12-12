from .wires import checked_batch


def resume(exchange, journal):
    point, _ = exchange.current()
    cutoff = point.revision
    for revision, rows in journal.recover():
        if revision > cutoff:
            additions = checked_batch(rows, point.rows)
            point = point.advance(revision, additions)
    return point
