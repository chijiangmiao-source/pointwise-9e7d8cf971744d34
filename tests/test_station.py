import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from board.reader import Reader
from board.station import Station
from handover_fixture import overlap


class StationTests(unittest.TestCase):
    def test_whole_batch_and_readpoints(self):
        with TemporaryDirectory() as directory:
            station = Station(directory)
            cold = Reader(station.issue())
            self.assertEqual((cold.revision, cold.route(15, 15), cold.route(0, 15)), (0, [], None))
            station.accept([(0, 0, 255)])
            first = station.point()
            with self.assertRaises(ValueError):
                station.accept([(8, 9, 10), (0, 7, 8)])
            self.assertIsNone(station.point().route(9, 10))
            self.assertEqual(station.accept([((1 << 64) - 1, 255, 2)]), 2)
            self.assertIsNone(first.route(0, 2))
            station.compact()
            expected = [(1 << 64) - 1, 0]
            for card in (station.issue(), Station(directory).issue()):
                field = Reader(card)
                self.assertEqual(field.route(2, 0, 999), expected)
                self.assertIsNone(field.route(2, 0, 0))

    def test_signed_tail_and_incomplete_record(self):
        with TemporaryDirectory() as directory:
            station = Station(directory)
            station.accept([(30, 0, 2)])
            station.compact()
            station.accept([(40, 2, 4)])
            with (Path(directory) / 'batch.wal').open('ab') as stream:
                stream.write(b'WLO')
            again = Station(directory)
            self.assertEqual(again.point().route(0, 4), [30, 40])
            self.assertIsNone(Reader(again.issue()).route(0, 4))
            self.assertEqual(again.accept([(50, 4, 6)]), 3)
            again.compact()
            self.assertEqual(Reader(Station(directory).issue()).route(6, 0), [50, 40, 30])

    def test_registration_during_actual_page_write(self):
        with TemporaryDirectory() as directory:
            self.assertEqual(overlap(directory), (1, 1, 2, None, [21], None))
            station = Station(directory)
            self.assertEqual(station.point().route(1, 2, 20), [21])
            self.assertEqual(Reader(station.issue()).revision, 1)
