import unittest,itertools
from src.statistics.terminal_allograph_transport import encode_words,exact_features,change_audit,select_top5
class Transport(unittest.TestCase):
 def test_all_smallword_subsets_theorem(self):
  for n in range(1,6):
   for word in itertools.product((1,2,3),repeat=n):
    for bits in itertools.product((False,True),repeat=3):
     selected={x for x,b in zip((1,2,3),bits) if b};encoded=encode_words([word],selected);a=change_audit([word],encoded,selected);self.assertEqual(a['changed_pattern_words'],int(word[-1] in selected and word[-1] in word[:-1]))
 def test_known_repeat_and_no_repeat(self):
  words=[[1,2,1,2],[1,2,3],[4],[2,2,2]];encoded=encode_words(words);self.assertEqual(encoded,[[1,2,1,-2],[1,2,-3],[-4],[2,2,-2]]);self.assertEqual(change_audit(words,encoded,None)['changed_pattern_words'],2)
 def test_ordinary_bijection_invariance(self):
  words=[[1,2,1],[3,2],[1]*51];a=exact_features(words);b=exact_features([[1000-3*x for x in w] for w in words]);self.assertEqual(a['pattern'],b['pattern']);self.assertEqual(a['frequency'],b['frequency']);self.assertEqual(a['length'],b['length'])
 def test_top5_prefix_only_ties(self):
  self.assertEqual(select_top5([[9,8,7,6,5,4],[9]]),[9,4,5,6,7]);self.assertEqual(select_top5([]),[])
 def test_exact_length_and_long_population(self):
  words=[[1,2,1],[2]*50,[2]*51];a=exact_features(words);b=exact_features(encode_words(words));self.assertEqual(a['integer_length'],b['integer_length']);self.assertEqual(a['length'],b['length']);self.assertEqual(a['retained_pattern_tokens'],2);self.assertEqual(b['long_excluded'],1)
 def test_frequency_split_and_renaming(self):
  self.assertEqual(exact_features([[1,2],[1,2]])['frequency'],exact_features(encode_words([[1,2],[1,2]]))['frequency']);self.assertNotEqual(exact_features([[1,1]])['frequency'],exact_features(encode_words([[1,1]]))['frequency'])
 def test_empty_population(self):
  self.assertEqual(exact_features([])['pattern'],{});self.assertEqual(encode_words([]),[])
 def test_reject_misaligned_or_zero(self):
  with self.assertRaises(ValueError):encode_words([[0]])
  with self.assertRaises(ValueError):exact_features([[0]])
  with self.assertRaises(ValueError):change_audit([[1,2]],[[-1,2]],None)
