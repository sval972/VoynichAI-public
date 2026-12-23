import unittest
from src.corpus.author_line_manifest import index_manifest,compare_exact_ids,project
class Tests(unittest.TestCase):
    def rows(self,b):return index_manifest(b)['rows']
    def test_empty(self):self.assertEqual(self.rows(b''),[])
    def test_unfinished(self):self.assertEqual(self.rows(b'1-2\ta')[0]['newline_kind'],'NONE')
    def test_crlf(self):self.assertEqual(self.rows(b'1-2\ta\r\n')[0]['payload_text'],'a')
    def test_cr_not_delimiter(self):self.assertEqual(self.rows(b'1-2\ta\r')[0]['payload_text'],'a\r')
    def test_first_tab(self):self.assertEqual(self.rows(b'1-2\ta\tb\n')[0]['payload_text'],'a\tb')
    def test_unicode_bytes(self):
        raw='1-2\tÄअ\n'.encode();r=self.rows(raw)[0];a,b=r['payload_byte_interval'];self.assertEqual(raw[a:b],'Äअ'.encode())
    def test_bom_not_removed(self):self.assertFalse(self.rows(b'\xef\xbb\xbf1-1\ta')[0]['id_valid'])
    def test_invalid_ids(self):
        for x in ['0-1','1-0','01-1','1-01','١-1','+1-1','1-1 ',' 1-1','1/1','1--1']:self.assertFalse(self.rows((x+'\tx').encode())[0]['id_valid'])
    def test_no_tab(self):self.assertEqual(self.rows(b'1-1 x')[0]['status'],'NO_TAB')
    def test_blank_retained(self):self.assertEqual(len(self.rows(b'\n\n')),2)
    def test_invalid_utf8(self):
        with self.assertRaises(UnicodeDecodeError):index_manifest(b'1-1\t\xff')
    def test_exact(self):
        a=dict(id_text='1-1',payload_text='a');b=self.rows(b'1-1\ta');c=compare_exact_ids([a],b);self.assertTrue(c['records'][0]['views']['RAW_PAYLOAD']['equal'])
    def test_insert_delete_no_resync(self):
        a=[dict(id_text='1-1',payload_text='a')];b=self.rows(b'1-2\ta');self.assertEqual({r['status'] for r in compare_exact_ids(a,b)['records']},{'OLD_ONLY','AUTHOR_ONLY'})
    def test_duplicate_blocked(self):
        a=[dict(id_text='1-1',payload_text='a')];b=self.rows(b'1-1\ta\n1-1\ta\n');self.assertEqual(compare_exact_ids(a,b)['records'][0]['status'],'DUPLICATE_ID_BLOCKS_PAIRING')
    def test_views_keep_case_hash(self):
        self.assertNotEqual(project('# N','NONLAYOUT'),project('n','NONLAYOUT'));self.assertEqual(project(' a  b ','ASCII_OUTER_TRIM'),'a  b')
    def test_no_unicode_normalization(self):self.assertNotEqual(project('ä','NONLAYOUT'),project('a\u0308','NONLAYOUT'))
    def test_invalid_rows_retained(self):
        c=compare_exact_ids([],self.rows(b'bad\tx\n'));self.assertEqual(len(c['invalid_author_rows']),1);self.assertTrue(c['all_author_rows_retained'])
if __name__=='__main__':unittest.main()
