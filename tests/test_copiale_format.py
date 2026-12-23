import unittest
from src.corpus.copiale_format import format_index,pair_inventory
C='CIPHER_INPUT_DEVELOPMENT';A='TRUTH_ONLY_DEVELOPMENT'
class Tests(unittest.TestCase):
    def f(self,t,role=C):return format_index(t.encode('utf8'),role)
    def test_lossless(self):
        d=self.f('  ## PAGE 1\r\n x.  z\n');self.assertEqual(''.join(r['raw_utf8_text'] for r in d['lines']),'  ## PAGE 1\r\n x.  z\n')
    def test_unicode_byte_offsets(self):self.assertEqual(self.f('א β')['lines'][0]['candidate_fields'][1]['start_byte'],3)
    def test_indented_header(self):self.assertEqual(self.f(' \t## PAGE 1')['pages'][0]['page_id'],'1')
    def test_crlf(self):self.assertEqual(self.f('a\r\n')['lines'][0]['newline_kind'],'CRLF')
    def test_unfinished(self):self.assertEqual(self.f('a')['indexed_bytes'],1)
    def test_wrapped_body_run(self):self.assertEqual(self.f('## PAGE 1\na b\nc\n\nd\n')['body_runs'][0]['line_indices'],[1,2])
    def test_catchword_attachment(self):self.assertEqual(self.f('## PAGE 1\n#grr z')['lines'][1]['candidate_fields'][0]['text'],'grr')
    def test_bare_catchword(self):
        self.assertEqual(self.f('#')['lines'][0]['candidate_fields'],[]);self.assertFalse(pair_inventory(self.f(''),self.f('',A))['ready_for_page_scoped_correspondence'])
    def test_unknown_page_comment(self):self.assertEqual(self.f('## PAGE x')['summary']['unparsed_PAGE_like_lines'],[0])
    def test_duplicate_pages(self):
        d=self.f('## PAGE 1\n## PAGE 1');self.assertEqual(d['summary']['duplicate_page_ids'],['1']);self.assertEqual(pair_inventory(d,self.f('## PAGE 1',A))['rows'][0]['status'],'DUPLICATE_EITHER')
    def test_preheader(self):self.assertEqual(self.f('a\n## PAGE 1')['summary']['unassigned_body_line_indices'],[0])
    def test_case_and_answer_notation(self):
        f=self.f('*tri* geselleN',A)['lines'][0]['candidate_fields'];self.assertTrue(f[0]['literal_asterisk']);self.assertTrue(f[1]['ASCII_uppercase']);self.assertEqual(f[1]['text'],'geselleN')
    def test_question_braces(self):
        f=self.f('{uh?} local')['lines'][0]['candidate_fields'][0];self.assertTrue(f['literal_question_mark'] and f['literal_brace'])
    def test_comments_not_body(self):self.assertEqual(self.f(' ## note\n')['lines'][0]['candidate_fields'],[])
    def test_role_rejection(self):
        with self.assertRaises(ValueError):self.f('a','FINAL')
    def test_page_change_flush(self):
        d=self.f('## PAGE 1\na\n## PAGE 2\nb');self.assertEqual([r['page_id'] for r in d['body_runs']],['1','2']);self.assertEqual(pair_inventory(d,self.f('## PAGE 1',A))['rows'][1]['status'],'MISSING_ANSWER')
if __name__=='__main__':unittest.main()
