import unittest,copy
from src.corpus.source_view_projection import project_ar_letters
from tools.E653_independent_projection import verify_projection
class ProjectionTests(unittest.TestCase):
    def check(self,s,offset=0):
        r=project_ar_letters(s,offset);verify_projection(s,offset,r);return r
    def test_literal_letters_and_alef_variants(self):self.assertEqual(self.check('أإآاة')['projected_word'],'أإآاة')
    def test_declared_mark_tatweel_deletion(self):
        r=self.check('عـرَعَر',9);self.assertEqual(r['projected_word'],'عرعر');self.assertEqual(len(r['removed_source_characters']),3)
    def test_multibyte_offsets(self):
        r=self.check('أَ',5);self.assertEqual(r['kept_source_characters'][0]['end_byte'],7);self.assertEqual(r['removed_source_characters'][0]['start_byte'],7)
    def test_unsupported_script_retained(self):
        r=self.check('أb');self.assertEqual(r['status'],'UNSUPPORTED_SOURCE_WORD');self.assertIsNone(r['projected_word']);self.assertEqual(r['raw_text'],'أb')
    def test_empty_after_deletion_separate(self):self.assertEqual(self.check('ـَ')['status'],'EMPTY_PROJECTED_FORM')
    def test_no_canonical_unicode_folding(self):self.assertNotEqual(self.check('أ')['projected_word'],self.check('أ')['projected_word'])
    def test_joiner_not_silently_removed(self):self.assertEqual(self.check('اب\u200cجد')['status'],'UNSUPPORTED_SOURCE_WORD')
    def test_four_byte_scalar_offset(self):
        r=self.check('\U0001ee00',2);self.assertEqual(r['source_end_byte'],6);self.assertEqual(r['status'],'ACCEPTED')
    def test_damaged_deletion_ledger_rejected(self):
        r=self.check('أَ');r['removed_source_characters']=[]
        with self.assertRaises(AssertionError):verify_projection('أَ',0,r)
    def test_damaged_offset_rejected(self):
        r=self.check('أ');r['source_end_byte']+=1
        with self.assertRaises(AssertionError):verify_projection('أ',0,r)
