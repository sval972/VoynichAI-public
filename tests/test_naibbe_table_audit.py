import unittest,tempfile
from pathlib import Path
from src.statistics.naibbe_table_audit import parse_table,inventory,inverse,source_functions,Rows,ACTIVE,TABLES,STATES,LETTERS
class NaibbeQualification(unittest.TestCase):
 def test_exact_header(self):
  with self.assertRaises(ValueError):parse_table(b'code,glyph\nunigram_alpha_a,x\n')
 def test_duplicate(self):
  with self.assertRaises(ValueError):parse_table(b'code,glyphs\nunigram_alpha_a,x\nunigram_alpha_a,y\n')
 def test_empty(self):
  with self.assertRaises(ValueError):parse_table(b'code,glyphs\nunigram_alpha_a,\n')
 def test_extra_field(self):
  with self.assertRaises(ValueError):parse_table(b'code,glyphs\nunigram_alpha_a,x,y\n')
 def test_bad_state(self):
  with self.assertRaises(ValueError):parse_table(b'code,glyphs\nbigram_alpha_a,x\n')
 def test_bad_table(self):
  with self.assertRaises(ValueError):parse_table(b'code,glyphs\nunigram_delta_a,x\n')
 def test_bad_letter(self):
  with self.assertRaises(ValueError):parse_table(b'code,glyphs\nunigram_alpha_A,x\n')
 def test_utf8_failure(self):
  with self.assertRaises(UnicodeDecodeError):parse_table(b'code,glyphs\nunigram_alpha_a,\xff\n')
 def test_bom(self):self.assertEqual(parse_table(b'\xef\xbb\xbfcode,glyphs\nunigram_alpha_a,x\n')[0]['glyphs'],'x')
 def test_literal_spaces(self):self.assertEqual(parse_table(b'code,glyphs\nunigram_alpha_a, x \n')[0]['glyphs'],' x ')
 def test_quoted_unicode(self):self.assertEqual(parse_table('code,glyphs\nunigram_alpha_a,"ע,α"\n'.encode())[0]['glyphs'],'ע,α')
 def test_active_domain(self):self.assertEqual((len(ACTIVE),set(LETTERS)-set(ACTIVE)),(23,set('jkw')))
 def test_fallback_cartesian(self):
  m,r,c,cat=inventory([]);self.assertEqual(sum(len(x) for x in cat.values()),24336);self.assertEqual(len(c['unigram']),156);self.assertEqual(c['prefix'][0][2],'prefix_alpha_a')
 def test_harmless_alias(self):
  rows=[{'code':'prefix_alpha_a','glyphs':'x'},{'code':'prefix_beta1_a','glyphs':'x'},{'code':'suffix_alpha_b','glyphs':'y'}];m,r,c,cat=inventory(rows);self.assertEqual(inverse('xy',r),([],['ab']));self.assertEqual(len(cat['xy']),2)
 def test_different_plaintexts(self):
  rows=[{'code':'prefix_alpha_a','glyphs':'x'},{'code':'prefix_beta1_c','glyphs':'x'},{'code':'suffix_alpha_b','glyphs':'y'}];self.assertEqual(inverse('xy',inventory(rows)[1]),([],['ab','cb']))
 def test_unigram_and_bigram(self):
  rows=[{'code':'unigram_alpha_c','glyphs':'xy'},{'code':'prefix_alpha_a','glyphs':'x'},{'code':'suffix_alpha_b','glyphs':'y'}];self.assertEqual(inverse('xy',inventory(rows)[1]),(['c'],['ab']))
 def test_two_splits(self):
  rows=[{'code':'prefix_alpha_a','glyphs':'x'},{'code':'suffix_alpha_b','glyphs':'yz'},{'code':'prefix_alpha_c','glyphs':'xy'},{'code':'suffix_alpha_d','glyphs':'z'}];self.assertEqual(inverse('xyz',inventory(rows)[1]),([],['ab','cd']))
 def test_empty_inverse(self):self.assertEqual(inverse('',inventory([])[1]),([],[]))
 def test_rows_preserve_order(self):
  rows=[{'code':'a','glyphs':'x'},{'code':'b','glyphs':'y'}];self.assertEqual(list(Rows(rows).iterrows()),list(enumerate(rows)))
 def test_adapter_excludes_top_level(self):
  base=Path.cwd()/'cache'/'E201_fixtures';base.mkdir(exist_ok=True);p=base/'toy.py';p.write_text('raise RuntimeError("must not run")\ndef ok(x):\n return x+1\n',encoding='utf8');self.assertEqual(source_functions(p,['ok'])['ok'](2),3)
 def test_adapter_missing_function(self):
  p=Path.cwd()/'cache'/'E201_fixtures'/'missing.py';p.parent.mkdir(exist_ok=True);p.write_text('def ok():\n return 1\n',encoding='utf8')
  with self.assertRaises(ValueError):source_functions(p,['absent'])
 def test_adapter_forbids_io(self):
  p=Path.cwd()/'cache'/'E201_fixtures'/'io.py';p.parent.mkdir(exist_ok=True);p.write_text('def bad():\n return open("irrelevant")\n',encoding='utf8')
  with self.assertRaises(ValueError):source_functions(p,['bad'])
if __name__=='__main__':unittest.main()
