import unittest
from tools.E383_archive_descriptors import combine
class Descriptors(unittest.TestCase):
    def test_duplicate(self):self.assertEqual(combine([{'cache/fixture':'a'*64},{'cache/fixture':'a'*64}]),{'cache/fixture':'a'*64})
    def test_conflict(self):
        with self.assertRaises(ValueError):combine([{'cache/fixture':'a'*64},{'cache/fixture':'b'*64}])
    def test_malformed(self):
        with self.assertRaises(ValueError):combine([{'cache/fixture':'bad'}])
    def test_escape(self):
        with self.assertRaises(ValueError):combine([{'../outside':'a'*64}])
