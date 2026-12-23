import unittest
from src.corpus.medical_heading_lines import heading_lines
class Tests(unittest.TestCase):
    def f(self,t,b=0):return list(heading_lines(t.encode('utf8'),b))
    def test_empty(self):self.assertEqual(self.f(''),[])
    def test_unicode_offsets(self):
        d=self.f('א\n### | عرعر');self.assertEqual(d[1]['start_byte'],3);self.assertEqual(d[1]['heading_parse']['title_start_byte'],9)
    def test_crlf(self):self.assertEqual(self.f('a\r\n')[0]['newline_kind'],'CRLF')
    def test_no_final_newline(self):self.assertEqual(self.f('a\r')[0]['raw_utf8_text'],'a\r')
    def test_header_not_candidate(self):self.assertFalse(self.f('### | a\n',8)[0]['is_heading_like'])
    def test_crossing(self):self.assertEqual(self.f('### | a',2)[0]['region'],'CROSSES_BODY_BOUNDARY')
    def test_pipes(self):self.assertEqual(self.f('### || abc')[0]['heading_parse']['marker_run'],'||')
    def test_dollars(self):self.assertEqual(self.f('### $$ abc')[0]['heading_parse']['marker_class'],'DOLLAR_ONLY')
    def test_mixed(self):self.assertEqual(self.f('### |$ abc')[0]['heading_parse']['marker_class'],'MIXED_MARKERS')
    def test_unparsed(self):
        for text in ['###bad','### text']:self.assertEqual(self.f(text)[0]['heading_parse']['marker_class'],'UNPARSED')
    def test_tabs(self):self.assertEqual(self.f('###\t|\tabc')[0]['heading_parse']['title_original'],'abc')
    def test_title_trailing_spaces(self):self.assertEqual(self.f('### | abc  ')[0]['heading_parse']['title_original'],'abc  ')
if __name__=='__main__':unittest.main()
