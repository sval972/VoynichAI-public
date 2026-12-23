import unittest
from src.corpus.openiti_version_metadata_blocks_v2 import inspect_blocks
class BlockTests(unittest.TestCase):
    def test_multiline_url_retained(self):
        b=b'90#VERS#COMMENT##: a\n    https://example.org/a:b\n90#VERS#DATE#####: YYYY-MM-DD\n';d=inspect_blocks(b);self.assertEqual(len(d['records']),2);self.assertIn('a:b',d['records'][0]['raw_text'])
    def test_duplicate_keys_retained(self):
        d=inspect_blocks(b'90#VERS#DATE#####: a\n90#VERS#DATE#####: b\n');self.assertEqual(d['duplicate_keys_preserved'],1);self.assertEqual(len(d['records']),2)
    def test_byte_offsets_with_unicode(self):
        b='90#VERS#COMMENT##: أب\n00#VERS#URI######: x'.encode('utf8');d=inspect_blocks(b)
        for r in d['records']:self.assertEqual(b[r['start_byte']:r['end_byte']].decode('utf8'),r['raw_text'])
    def test_crlf_unchanged(self):
        b=b'90#VERS#COMMENT##: a\r\n    b\r\n';self.assertEqual(inspect_blocks(b)['records'][0]['raw_text'].encode('utf8'),b)
    def test_missing_final_newline_unchanged(self):
        b=b'00#VERS#URI######: x';self.assertEqual(inspect_blocks(b)['records'][0]['raw_text'].encode('utf8'),b)
    def test_unsupported_yaml_rejected(self):
        with self.assertRaises(ValueError):inspect_blocks(b'!!python/object:danger {}')
    def test_unindented_unknown_line_rejected(self):
        with self.assertRaises(ValueError):inspect_blocks(b'00#VERS#URI######: x\nnot-a-field')
    def test_invalid_utf8_rejected(self):
        with self.assertRaises(UnicodeDecodeError):inspect_blocks(b'00#VERS#URI######: \xff')

class UnpaddedKeyTests(unittest.TestCase):
    def test_unpadded_annotator_key_and_continuation(self):
        b=b'90#VERS#ANNOTATOR: placeholder\n    continued\n90#VERS#ISSUES###: X';d=inspect_blocks(b);self.assertEqual(len(d['records']),2);self.assertEqual(d['records'][0]['key_literal'],'90#VERS#ANNOTATOR')
