import multiprocessing
import signal
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from board.reader import Reader
from board.station import Station


BASE = [(10, 0, 1), (20, 1, 2)]
EXTRA = [(21, 1, 2)]


def overlap(directory):
    station = Station(directory)
    station.accept(BASE)
    old = station.point()
    half = Event()
    release = Event()

    def hold(stage):
        if stage == 'half':
            half.set()
            if not release.wait(15):
                raise TimeoutError('card half was not released')

    with ThreadPoolExecutor(max_workers=2) as workers:
        writing = workers.submit(station.compact, hold)
        try:
            if not half.wait(10):
                raise TimeoutError('card half not reached')
            def add_and_read():
                revision = station.accept(EXTRA)
                return revision, station.point().route(1, 2, 20)
            added, new_route = workers.submit(add_and_read).result(timeout=8)
            old_route = old.route(1, 2, 20)
        finally:
            release.set()
        issued = writing.result(timeout=10)
    reader = Reader(station.issue())
    return (issued, reader.revision, added, old_route, new_route, reader.route(1, 2, 20))


def _writing(directory, target, pipe):
    def block(stage):
        if stage == target:
            pipe.send(stage)
            pipe.recv()
    try:
        Station(directory).compact(block)
    finally:
        pipe.close()


def stop_at(directory, stage):
    context = multiprocessing.get_context('spawn')
    parent, child = context.Pipe()
    process = context.Process(target=_writing, args=(directory, stage, child))
    process.start()
    child.close()
    try:
        if not parent.poll(15) or parent.recv() != stage:
            raise RuntimeError('writer did not reach the requested disk boundary')
        process.kill()
        process.join(10)
        if process.exitcode != -signal.SIGKILL:
            raise RuntimeError(f'unexpected writer exit {process.exitcode}')
    finally:
        if process.is_alive():
            process.kill()
            process.join(10)
        parent.close()
        process.close()


def reconnect(directory, stage):
    before = overlap(directory)
    stop_at(directory, stage)
    station = Station(directory)
    card = Reader(station.issue())
    online = station.point().route(1, 2, 20)
    picked = card.route(1, 2, 20)
    station.compact()
    continued = Reader(station.issue()).route(1, 2, 20)
    reopened = Station(directory)
    return {'before': before, 'revision': card.revision, 'online': online, 'picked': picked,
            'continued': continued, 'again': reopened.point().route(1, 2, 20),
            'again_card': Reader(reopened.issue()).route(1, 2, 20)}
