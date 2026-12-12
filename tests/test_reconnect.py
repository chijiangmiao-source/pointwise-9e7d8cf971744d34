import unittest
from tempfile import TemporaryDirectory
from handover_fixture import reconnect


class ReconnectTests(unittest.TestCase):
    def check_stop(self, stage, version, picked):
        with TemporaryDirectory() as directory:
            result = reconnect(directory, stage)
        self.assertEqual(result['before'], (1, 1, 2, None, [21], None))
        self.assertEqual(result['revision'], version)
        self.assertEqual(result['online'], [21])
        self.assertEqual(result['picked'], picked)
        self.assertEqual(result['continued'], [21])
        self.assertEqual(result['again'], [21])
        self.assertEqual(result['again_card'], [21])

    def test_half(self):
        self.check_stop('half', 1, None)

    def test_settled(self):
        self.check_stop('settled', 2, [21])
