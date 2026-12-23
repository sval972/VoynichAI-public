import unittest,math
from collections import Counter
from src.corpus.structured_tei import inventory
from src.corpus.abbreviation_pairs import build,align,token_stats,conditional,split_markers
from tests.test_structured_tei import doc,w

def data(body):
 raw=doc('<pb ed="ms" n="1"/><lb ed="ms" n="1"/>'+body);root,meta,records,events=inventory(raw);return build(root,records)
class AbbreviationTests(unittest.TestCase):
 def test_aligned_multiple_markers(self):
  rows,ev,runs=data(w('a<am>x</am>b<am>z</am>','a<ex>nn</ex>b<ex>rr</ex>'))
  self.assertEqual(rows[0]['class'],'marked_changed');self.assertEqual(rows[0]['outside_chunks'],['a','b','']);self.assertEqual(len(rows[0]['spans']),2)
 def test_unchanged_and_marked_identity(self):
  rows,_,_=data(w()+w('a<am>x</am>','a<ex>x</ex>'))
  self.assertEqual([r['class'] for r in rows],['unchanged','marked_unchanged'])
 def test_mismatched_surroundings_counts(self):
  rows,_,_=data(w('a<am>x</am>','b<ex>rr</ex>')+w('a<am>x</am>','arr'))
  self.assertEqual([r['reason'] for r in rows],['outside_text_mismatch','marker_count_mismatch'])
 def test_nested_empty_wrong_markers(self):
  rows,_,_=data(w('<am><am>x</am></am>','<ex>x</ex>')+w('a<am/>','a<ex>x</ex>')+w('<ex>x</ex>','<ex>x</ex>'))
  self.assertEqual([r['reason'] for r in rows],['nested_or_unsupported_marker','empty_marker','unexpected_variant_markup'])
 def test_transparent_and_unknown(self):
  rows,_,_=data(w('<hi>a<am>x</am></hi>','a<seg><ex>rr</ex></seg>')+w('a<mystery>x</mystery>','ax'))
  self.assertEqual(rows[0]['class'],'marked_changed');self.assertEqual(rows[1]['reason'],'E012_flags')
 def test_exclusions_gaps_punctuation_break(self):
  rows,ev,runs=data(w()+w('x','y')+w()+'<gap/>'+w()+'<me:punct>.</me:punct>'+w())
  self.assertEqual([len(r['record_ids']) for r in runs],[1,1,1,1])
 def test_names_transparent_structures_break(self):
  _,_,runs=data(w()+'<name>'+w()+'</name><p>'+w()+w()+'</p>'+w())
  self.assertEqual([len(r['record_ids']) for r in runs],[2,2,1])
 def test_repeated_line_labels_still_break(self):
  _,_,runs=data(w()+w()+'<lb ed="ms" n="1"/>'+w()+w())
  self.assertEqual([len(r['record_ids']) for r in runs],[2,2]);self.assertNotEqual(runs[0]['line_event_path'],runs[1]['line_event_path'])
 def test_outside_text_and_internal_milestone(self):
  _,_,runs=data(w()+'stray'+w('a<lb ed="ms" n="2"/>b','ab')+w())
  self.assertEqual([len(r['record_ids']) for r in runs],[1,1])
 def test_conditional_uses_pair_marginal(self):
  s=token_stats(['aba','abb']);self.assertEqual(s['within_pairs'],4);self.assertAlmostEqual(s['within_conditional_entropy_bits'],.5)
  self.assertAlmostEqual(conditional(Counter({('a','a'):2,('a','b'):2,('b','a'):4})),.5)
 def test_identity_and_empty_stats(self):
  a=token_stats(['\u00e1','a\u0301','\ue000x']);self.assertEqual(a,token_stats(['\u00e1','a\u0301','\ue000x']));self.assertEqual(a['codepoints'],5)
  self.assertIsNone(token_stats([])['within_conditional_entropy_bits']);self.assertIsNone(token_stats(['a'])['within_conditional_entropy_bits'])
if __name__=='__main__':unittest.main()

