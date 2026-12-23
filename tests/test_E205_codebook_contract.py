import unittest
from copy import deepcopy
from collections import Counter
from tools.E205_codebook_helpers import validate_rows,source_books,permuted_word,label_permute,layout_fingerprint,assert_label_invariant,aggregate
from src.statistics.reading_graph import ReadingGraph
class CodebookContract(unittest.TestCase):
 def fixture(self):return [dict(page='fToyr',folio_group='fToy',fold=2,token='abc',length=3,locus_id='fToyr.1',token_index=0,extra_uncertainty='retained')],{'fToy':dict(split='train',pages=['fToyr'])},{'fToy':2}
 def test_preserve_fields(self):
  rows,split,folds=self.fixture();self.assertIs(validate_rows(rows,split,folds),rows);self.assertEqual(rows[0]['extra_uncertainty'],'retained')
 def test_nontrain(self):
  rows,s,f=self.fixture();s['fToy']['split']='validation'
  with self.assertRaises(ValueError):validate_rows(rows,s,f)
 def test_missing_group(self):
  rows,s,f=self.fixture()
  with self.assertRaises(ValueError):validate_rows(rows,{},f)
 def test_wrong_page(self):
  rows,s,f=self.fixture();s['fToy']['pages']=[]
  with self.assertRaises(ValueError):validate_rows(rows,s,f)
 def test_wrong_fold(self):
  rows,s,f=self.fixture();rows[0]['fold']=1
  with self.assertRaises(ValueError):validate_rows(rows,s,f)
 def test_noninteger_fold(self):
  rows,s,f=self.fixture();rows[0]['fold']=2.0
  with self.assertRaises(ValueError):validate_rows(rows,s,f)
 def test_empty_word(self):
  rows,s,f=self.fixture();rows[0]['token']='';rows[0]['length']=0
  with self.assertRaises(ValueError):validate_rows(rows,s,f)
 def test_length_mismatch(self):
  rows,s,f=self.fixture();rows[0]['length']=4
  with self.assertRaises(ValueError):validate_rows(rows,s,f)
 def test_position(self):
  rows,s,f=self.fixture();rows[0]['token_index']=1
  with self.assertRaises(ValueError):validate_rows(rows,s,f)
 def test_locus(self):
  rows,s,f=self.fixture();rows[0]['locus_id']='fWrong.1'
  with self.assertRaises(ValueError):validate_rows(rows,s,f)
 def test_dictionary_distinction(self):
  u=[dict(active=True,ciphertext='y',plaintext='a',code='unigram_alpha_a')];b=[dict(active=True,ciphertext='x',plaintext='bc',prefix_code='prefix_alpha_b',suffix_code='suffix_alpha_c',v1_accepted=True,v2_safe=False)];books,p,v=source_books(u,b);self.assertIn('x',books['v1']);self.assertNotIn('x',books['v2'])
 def test_raw_aliases_retained(self):
  u=[dict(active=True,ciphertext='x',plaintext='a',code=c) for c in ('unigram_alpha_a','unigram_beta1_a')];books,p,v=source_books(u,[]);self.assertEqual(books['v1']['x'],['a']);self.assertEqual(len(v['v1']['x']),2)
 def test_permutation_literal(self):
  text='æe\u0301ao';out=permuted_word(text,205003);self.assertEqual(Counter(out),Counter(text));self.assertEqual(out,permuted_word(text,205003))
 def test_homopolymer(self):self.assertEqual(permuted_word('aaaa',205003),'aaaa')
 def test_reverse_labels(self):self.assertEqual(label_permute(label_permute('abcdef')), 'abcdef')
 def test_fingerprint_ignores_unused_score(self):
  rows,s,f=self.fixture();other=deepcopy(rows);other[0]['base_nll_bits']=17;self.assertEqual(layout_fingerprint(rows),layout_fingerprint(other))
 def test_noncanonical_label(self):
  with self.assertRaises(ValueError):source_books([dict(active=True,ciphertext='x',plaintext='!',code='unigram_alpha_a')],[])
 def test_label_invariance_with_alias_paths(self):
  original=ReadingGraph({'x':['a'],'xx':['bc']}).parse('xxx');control=ReadingGraph({'x':[label_permute('a')],'xx':[label_permute('bc')]}).parse('xxx');assert_label_invariant(original,control)
 def test_empty_group_denominator(self):
  z=aggregate([],{});self.assertEqual((z['occurrences'],z['supported_tokens'],z['types']),(0,0,0));self.assertEqual(z['minimum_component_histogram'],{})
if __name__=='__main__':unittest.main()
