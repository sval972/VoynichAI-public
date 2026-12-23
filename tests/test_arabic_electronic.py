import unittest
from src.corpus.arabic_electronic import chunks,runs
LETTERS='ءآأؤإئابتثجحخدذرزسشصضطظعغفقكلمنهويىةٱ';MARKS=[chr(i) for i in range(0x64b,0x653)]+['\u0670']
class Arabic(unittest.TestCase):
 def c(self,s):return chunks(s,LETTERS,MARKS)
 def test_hamza(self):self.assertEqual(self.c('ا\u0654')[0]['normalized_core'],'أ')
 def test_distinct(self):self.assertEqual([r['normalized_core'] for r in self.c('أ إ آ ا')],['أ','إ','آ','ا'])
 def test_vowels(self):self.assertEqual(self.c('عَلَم')[0]['normalized_core'],'علم');self.assertEqual(len(self.c('عَلَم')[0]['removed_vowels']),2)
 def test_punctuation(self):self.assertEqual(self.c('«علم،»')[0]['normalized_core'],'علم')
 def test_internal(self):self.assertFalse(self.c('علم(طب)')[0]['eligible'])
 def test_foreign(self):self.assertFalse(self.c('علمx')[0]['eligible'])
 def test_digits(self):self.assertFalse(self.c('123')[0]['eligible'])
 def test_brackets(self):r=self.c('[علم]')[0];self.assertTrue(r['literal_notation']);self.assertTrue(r['eligible'])
 def test_break(self):rr=runs(self.c('علم علم 2 طب طب'));self.assertEqual([len(r) for r in rr],[2,2])
 def test_spans(self):s='  علم\nطب ';rr=self.c(s);self.assertEqual([s[r['paragraph_text_start']:r['paragraph_text_end']] for r in rr],['علم','طب'])
 def test_empty(self):self.assertFalse(self.c('[]')[0]['eligible']);self.assertEqual(self.c(''),[])
 def test_tatweel(self):self.assertFalse(self.c('عـلم')[0]['eligible'])
 def test_wasla(self):self.assertTrue(self.c('ٱسم')[0]['eligible'])
 def test_unregistered_mark(self):self.assertFalse(self.c('ع\u0656لم')[0]['eligible'])
if __name__=='__main__':unittest.main()
