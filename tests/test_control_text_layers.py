import unittest,json
from pathlib import Path
from src.corpus.control_text_layers import hebrew_verse,usfm_verse,latin_verse,parse_book,ParseError
ROOT=Path(__file__).resolve().parents[1]
class ControlTextTests(unittest.TestCase):
 def test_english_footnote(self):
  r=usfm_verse(r'\v 1 God\f + \fr 1:1 \ft Hebrew \+wh אֱלֹהִים\+wh*.\f* said.');self.assertEqual(r['text'],'God said.');self.assertEqual(sum(s['kind']=='footnote' for s in r['segments']),1)
 def test_apostrophe_outside_word(self):
  r=usfm_verse(r'\v 1 \w Jacob|strong="H1"\w*’s \w body\w*.');self.assertEqual(r['text'],'Jacob’s body.')
 def test_adjacent_word_wrappers(self):self.assertEqual(usfm_verse(r'\v 1 \w ab\w*\w cd\w*.')['text'],'abcd.')
 def test_paragraph_heading(self):
  r=usfm_verse('\\v 1 Alpha\n\\s1 A heading\n\\p\nBeta');self.assertNotIn('heading',r['text']);self.assertIn('Beta',r['text'])
 def test_style(self):self.assertEqual(usfm_verse(r'\v 1 \bk Book \w Name|x="1"\w*\bk*.')['text'],'Book Name.')
 def test_nested_note_words(self):
  r=usfm_verse(r'\v 1 A\f + \ft \bk See \+w note|x="1"\+w*\bk*.\f* B');self.assertEqual(r['text'],'A B')
 def test_bad_usfm(self):
  for raw in [r'\v 1 a\f + note',r'\v 1 a\w bad',r'\v 1 a\zz xyz',r'\v 1 a\w*x',r'\v 1 \bk unclosed',r'\v 1 a\f + \w bad\+w*\f*',r'\v 1 a\f + \f + nested\f*\f*',r'\v 1 a\f + bad\?\f*']:
   with self.assertRaises(ParseError,msg=raw):usfm_verse(raw)
 def test_hebrew_notes(self):
  raw='<verse osisID="Gen.1.1"><w id="x" morph="HN">ב/רא</w><note type="variant"><rdg type="x-qere"><w>אחר</w></rdg>English</note><seg type="x-sof-pasuq">׃</seg></verse>';r=hebrew_verse(raw);self.assertEqual(r['text'],'ב/רא');self.assertEqual(len(r['base_words']),1);self.assertEqual(len(r['events']),2);self.assertIn('אחר',r['events'][0]['raw'])
 def test_hebrew_large_and_language(self):
  raw='<verse osisID="Gen.1.1"><w id="a" morph="ANp" type="x-ketiv">א<seg type="x-large">ב</seg>/ג</w><seg type="x-maqqef">־</seg><w id="b" morph="HN">ד</w><seg type="x-pe">פ</seg></verse>';r=hebrew_verse(raw);self.assertEqual(r['text'],'אב/ג ד');self.assertEqual(r['base_words'][0]['morphology_language'],'A');self.assertTrue(r['base_words'][0]['ketiv']);self.assertEqual(len(r['events']),2)
 def test_bad_hebrew(self):
  for raw in ['<verse><bad>x</bad></verse>','<verse><w><note>x</note></w></verse>','<verse>direct<w>x</w></verse>','<verse><w id="x">a</w><w id="x">b</w></verse>']:
   with self.assertRaises(ParseError):hebrew_verse(raw)
 def test_latin_entities(self):
  self.assertEqual(latin_verse('{1:1} <B>cælum</B> &amp; terram.<BR>')['text'],' cælum & terram.')
 def test_bad_latin(self):
  for raw in ['{1:1} <script>x</script><BR>','{1:1} <B>x<BR>','{1:1} x']:
   with self.assertRaises(ParseError):latin_verse(raw)
 def test_chapter_boundary(self):
  raw='\\id GEN\n\\c 1\n\\v 1 Alpha\n\\c 2\n\\v 1 Beta';blocks,out=parse_book(raw,'English','GEN');self.assertEqual([b['id'] for b in blocks],['GEN.1.1','GEN.2.1']);self.assertEqual(blocks[0]['text'],'Alpha\n');self.assertTrue(out)
 def test_duplicate_verse(self):
  with self.assertRaises(ParseError):parse_book('\\id GEN\n\\c 1\n\\v 1 A\n\\v 1 B','English','GEN')
 def test_all_frozen_samples(self):
  samples=json.loads((ROOT/'results/E053/v1/samples.json').read_text(encoding='utf-8'));self.assertEqual(len(samples),40)
  for s in samples:
   fn=hebrew_verse if s['candidate']=='Hebrew' else latin_verse if s['candidate']=='Latin' else usfm_verse;r=fn(s['raw'],s['start']);self.assertTrue(r['text'].strip());self.assertNotIn('strong=',r['text']);self.assertNotIn('BHS',r['text'])
   if s['candidate']=='English':self.assertFalse(any('\u0590'<=c<='\u05ff' for c in r['text']))
   if s['candidate']=='English' and s['book']=='EXO' and s['verse']=='5':self.assertIn('Jacob’s',r['text'])
   if s['candidate']=='Hebrew' and s['book']=='EXO' and s['verse']=='3':self.assertEqual(len(r['base_words']),3)
if __name__=='__main__':unittest.main()
