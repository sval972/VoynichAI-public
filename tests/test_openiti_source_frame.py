import unittest
from src.corpus.openiti_source_frame import inspect_frame
class FrameTests(unittest.TestCase):
    def sample(self):return '######OpenITI#\n#META# title\t:: أب\n#META#Header#End#\n~~body PageV01P001'.encode('utf8')
    def test_byte_offset_not_character_offset(self):
        b=self.sample();d=inspect_frame(b);self.assertGreater(d['body_start_byte_offset'],d['header_end_character_offset']);self.assertEqual(b[d['body_start_byte_offset']:],b'\n~~body PageV01P001')
    def test_exact_header_preserved(self):
        b=self.sample();d=inspect_frame(b);self.assertEqual(d['header_text'].encode('utf8')+b[d['body_start_byte_offset']:],b);self.assertIn('\t',d['header_metadata_lines'][0])
    def test_no_final_newline_invented(self):self.assertFalse(inspect_frame(self.sample())['final_LF'])
    def test_bom_flag_not_silent_removal(self):
        b=b'\xef\xbb\xbf'+self.sample();d=inspect_frame(b);self.assertTrue(d['has_utf8_bom']);self.assertTrue(d['header_text'].startswith('\ufeff'))
    def test_duplicate_metadata_preserved(self):
        b=b'######OpenITI#\n#META# key :: a\n#META# key :: b\n#META#Header#End#\nbody';self.assertEqual(len(inspect_frame(b)['header_metadata_lines']),2)
    def test_bad_encoding_rejected(self):
        with self.assertRaises(UnicodeDecodeError):inspect_frame(self.sample()+b'\xff')
    def test_html_rejected(self):
        with self.assertRaises(ValueError):inspect_frame(b'<html>HTTP200 challenge</html>')
    def test_duplicate_marker_rejected(self):
        with self.assertRaises(ValueError):inspect_frame(self.sample()+b'#META#Header#End#')
    def test_empty_body_rejected(self):
        with self.assertRaises(ValueError):inspect_frame(b'######OpenITI#\n#META#Header#End#\n ')
    def test_line_endings_preserved(self):
        d=inspect_frame(self.sample().replace(b'\n',b'\r\n'));self.assertEqual(d['bare_LF_count'],0);self.assertEqual(d['CRLF_count'],3)
