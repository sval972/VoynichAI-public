import unittest
from src.corpus.conllu_schema_probe import inspect_line


class ProbeTests(unittest.TestCase):
    def test_comment(self):self.assertEqual(inspect_line('# text = word\n')['kind'],'COMMENT')
    def test_blank(self):self.assertEqual(inspect_line('\r\n')['kind'],'BLANK')
    def test_ten(self):self.assertTrue(inspect_line('1\t'+ '\t'.join(['_']*9))['ten_columns'])
    def test_nine_not_repaired(self):self.assertFalse(inspect_line('1\t'+ '\t'.join(['_']*8))['ten_columns'])
    def test_eleven_not_repaired(self):self.assertEqual(inspect_line('1\t'+ '\t'.join(['_']*10))['columns'],11)
    def test_mwt(self):self.assertEqual(inspect_line('1-2\tx')['id_kind'],'MWT_RANGE')
    def test_empty_node(self):self.assertEqual(inspect_line('2.1\tx')['id_kind'],'EMPTY_NODE')
    def test_ascii_ids_only(self):self.assertEqual(inspect_line('١\tx')['id_kind'],'UNKNOWN')
    def test_unicode_value_no_normalization(self):self.assertEqual(inspect_line('1\te\u0301\t'+ '\t'.join(['_']*8))['columns'],10)
    def test_whitespace_not_silently_trimmed(self):self.assertEqual(inspect_line(' 1\tx')['id_kind'],'UNKNOWN')
