import random
import unittest
from collections import defaultdict
from tempfile import TemporaryDirectory
from board.station import Station
from field_fixture import offsite, shift


def hand_away(rows, queries):
    with TemporaryDirectory() as directory:
        station = Station(directory)
        station.accept(rows)
        station.compact()
        card = station.issue()
    return offsite(card, queries)


def reachable(rows, start, end, cut):
    links = defaultdict(list)
    for number, a, b in rows:
        if number != cut:
            links[a].append(b)
            links[b].append(a)
    seen = {start}
    pending = [start]
    while pending:
        at = pending.pop()
        if at == end:
            return True
        for other in links[at]:
            if other not in seen:
                seen.add(other)
                pending.append(other)
    return False


def check_route(test, rows, query, route):
    start, end, cut = query
    if route is None:
        test.assertFalse(reachable(rows, start, end, cut), msg=f'false open circuit {query}')
        return
    test.assertIsInstance(route, list)
    numbers = {number: (a, b) for number, a, b in rows}
    seen = {start}
    at = start
    for number in route:
        test.assertIs(type(number), int)
        test.assertIn(number, numbers)
        test.assertNotEqual(number, cut)
        a, b = numbers[number]
        test.assertIn(at, (a, b))
        at = b if at == a else a
        test.assertNotIn(at, seen)
        seen.add(at)
    test.assertEqual(at, end)


class FieldTests(unittest.TestCase):
    def test_incident(self):
        self.assertEqual(hand_away(shift(), [(1, 2, 20)])['routes'], [[21]])

    def test_isolations_in_two_components(self):
        rows = [(17, 3, 1), (5, 1, 2), (12, 2, 3), (23, 2, 3), (11, 3, 4), (0, 5, 6)]
        queries = [(a, b, cut) for a in range(7) for b in range(7)
                   for cut in [None, 500] + [row[0] for row in rows]]
        result = hand_away(rows, queries)
        self.assertEqual(len(result['routes']), len(queries))
        for query, route in zip(queries, result['routes']):
            check_route(self, rows, query, route)

    def test_full_card(self):
        rng = random.Random(830016)
        rows = []
        used = set()

        def add(a, b):
            number = rng.getrandbits(64)
            while number in used:
                number = rng.getrandbits(64)
            used.add(number)
            rows.append((number, a, b))
            return number

        bridge = add(127, 128)
        for low, high in [(0, 128), (128, 255)]:
            for a in range(low, high - 1):
                add(a, a + 1)
        while len(rows) < 8192:
            low, high = rng.choice([(0, 128), (128, 255)])
            a, b = rng.sample(range(low, high), 2)
            add(a, b)
        queries = [(0, 254, bridge), (254, 0, None), (255, 255, bridge), (0, 255, None)]
        queries.extend((a, b, number) for number, a, b in rows[:255])
        rng.shuffle(rows)
        answer = hand_away(rows, queries)
        self.assertLessEqual(answer['bytes'], 6144)
        self.assertEqual(answer['revision'], 1)
        self.assertEqual(len(answer['routes']), len(queries))
        for query, route in zip(queries, answer['routes']):
            check_route(self, rows, query, route)
