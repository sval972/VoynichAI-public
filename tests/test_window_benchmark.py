import unittest
from src.statistics.window_benchmark import mark_units,windows,sample_indices,token_statistics,digest
from src.statistics.edge_coupling import mutual_information
from collections import Counter
class WindowBenchmarkTests(unittest.TestCase):
 def test_disjoint_windows_tails(self):
  w,s,h=windows([{'segment_id':'a','group_id':'x','content':list('abcdef')},{'segment_id':'b','group_id':'x','content':list('ghi')},{'segment_id':'c','group_id':'y','content':list('jklmnopq')}])
  self.assertEqual([x['content'] for x in w],[list('abcd'),list('jklm'),list('nopq')]);self.assertEqual(s['tail_tokens'],5);self.assertEqual(s['source_tokens'],17);self.assertFalse(s['pass'])
 def test_group_support(self):
  segments=[{'segment_id':str(i),'group_id':str(i%10),'content':['x']*4} for i in range(256)]
  self.assertTrue(windows(segments)[1]['pass']);segments[0]['content']=[];self.assertFalse(windows(segments)[1]['pass'])
 def test_marks_and_leading_marks(self):
  self.assertEqual(mark_units('a\u0301b\u0304'),['a\u0301','b\u0304']);self.assertEqual(mark_units('\u0301\u0304a'),['\u0301\u0304','a'])
 def test_exact_reversible_unicode(self):
  for t in ['\u00e1','a\u0301','\ue000\u0304x','a\u20dd','x\u0903','']:
   self.assertEqual(''.join(mark_units(t)),t)
  self.assertNotEqual(mark_units('\u00e1'),mark_units('a\u0301'))
 def test_unit_counts_not_codepoint_counts(self):
  s=token_statistics(['abc','abc'],[['A1','B1'],['A1','B1']]);self.assertEqual(s['units'],4);self.assertEqual(s['within_pairs'],2);self.assertEqual(s['within_conditional_entropy_bits'],0)
 def test_actual_pair_marginal(self):
  s=token_statistics(['aba','abb'],[list('aba'),list('abb')]);self.assertAlmostEqual(s['within_conditional_entropy_bits'],.5)
 def test_shared_sampling_replay(self):
  a=sample_indices(300,'same',128,1);self.assertEqual(a,sample_indices(300,'same',128,1));self.assertEqual(len(set(a)),128);self.assertNotEqual(a,sample_indices(300,'same',128,2))
  with self.assertRaises(ValueError):sample_indices(2,'x',3,0)
 def test_token_identity_under_units(self):
  forms=['a\u0301b','a\u0301b','c'];a=token_statistics(forms,list(map(list,forms)));b=token_statistics(forms,list(map(mark_units,forms)));self.assertEqual(a['counts']['tokens_sha256'],b['counts']['tokens_sha256']);self.assertEqual(a['distinct_fraction'],b['distinct_fraction'])
 def test_relabeling_invariance(self):
  forms=['aba','abb'];a=token_statistics(forms,list(map(list,forms)));b=token_statistics(forms,[[{'a':'A1','b':'B1'}[c] for c in t] for t in forms]);self.assertEqual(a['unigram_entropy_bits'],b['unigram_entropy_bits']);self.assertEqual(a['within_conditional_entropy_bits'],b['within_conditional_entropy_bits'])
  self.assertAlmostEqual(mutual_information(Counter({('a','x'):3,('b','y'):2})),mutual_information(Counter({('A1','X1'):3,('B1','Y1'):2})))
if __name__=='__main__':unittest.main()
