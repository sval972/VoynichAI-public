import unittest,copy
from src.corpus.lossless_external_index import index_source
from tools.E651_independent_index import verify_index
def spans(s,header=0):return list(index_source(s.encode('utf8'),header))
class IndexTests(unittest.TestCase):
    def check(self,s,header=0):
        b=s.encode('utf8');rows=list(index_source(b,header));verify_index(b,rows,header);return rows
    def test_multiscript_byte_offsets(self):self.check('أب שלום हिन्दी abc')
    def test_unicode_not_normalized(self):
        r=self.check('أ أ');self.assertNotEqual(r[0]['text'],r[2]['text'])
    def test_internal_joiner_preserved(self):
        r=self.check('اب\u200cجد');self.assertEqual(len(r),1);self.assertIn('INTERNAL_JOINER',r[0]['flags'])
    def test_standalone_joiners_not_removed(self):
        r=self.check('\u200cاب\u200d');self.assertEqual([x['kind'] for x in r],['OTHER','WORD','OTHER'])
    def test_orphan_mark(self):self.assertEqual(self.check('َ أب')[0]['kind'],'ORPHAN_MARK')
    def test_crlf_and_no_final_newline(self):self.check('a\r\nb')
    def test_page_and_milestone(self):
        r=self.check('PageV01P003 ms0001');self.assertEqual(r[0]['kind'],'STRUCTURAL_PAGE');self.assertEqual(r[-1]['kind'],'STRUCTURAL_MILESTONE')
    def test_embedded_marker_is_not_structural(self):
        r=self.check('xms0001 PageV01P003x أبms0001');self.assertFalse(any(x['kind'].startswith('STRUCTURAL_') for x in r))
    def test_continuation_not_word_repair(self):
        r=self.check('اب~~جد');self.assertEqual([x['kind'] for x in r],['WORD','STRUCTURAL_CONTINUATION','WORD'])
    def test_tatweel_and_marks_flagged(self):
        r=self.check('عـرَعَر');self.assertEqual(r[0]['flags'],['COMBINING_MARK','U+0640_TATWEEL'])
    def test_numbers_preserved(self):self.assertEqual(self.check('١٢Ⅳ')[0]['kind'],'NUMBER')
    def test_header_boundary_is_bytes(self):
        text='أ\nbody';r=self.check(text,len('أ\n'.encode('utf8')));self.assertEqual(r[0]['kind'],'SOURCE_HEADER')
    def test_mid_utf8_boundary_rejected(self):
        with self.assertRaises(UnicodeDecodeError):spans('أbody',1)
    def test_deleted_span_rejected(self):
        b=b'a b';r=list(index_source(b));r.pop(1)
        with self.assertRaises(AssertionError):verify_index(b,r)
    def test_mutated_text_rejected(self):
        b=b'abc';r=list(index_source(b));r[0]['text']='abd'
        with self.assertRaises(AssertionError):verify_index(b,r)
    def test_empty_source(self):self.check('')
