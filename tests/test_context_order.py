import unittest,itertools
from fractions import Fraction
from src.models.known_key_context import WordModel,decode
from src.models.context_path_reference import decoder
from src.statistics.context_order import segments,permutations,summarize
class ContextOrderTests(unittest.TestCase):
 def test_exhaustive(self):
  for fitting in [[['a','b'],['b','a']],[['a','a','b'],['a','b','c']],[['a'],['b']]]:
   m=WordModel(fitting);cs=[['a','b'],['<UNK>','a'],['a','b']];r=decode(m,cs);q=decoder(m.state())(cs);self.assertEqual(r,q);paths=[]
   for p in itertools.product(*cs):
    prob=Fraction(1);prev='<BOS>'
    for w in p:prob*=m.probability(prev,w);prev=w
    paths.append((prob,p))
   best=max(x[0] for x in paths);tops=[x[1] for x in paths if x[0]==best];self.assertEqual(r['bigram'],list(min(tops,key=lambda p:tuple(reversed(p)))));self.assertEqual(r['optimal_paths'],len(tops))
 def test_unknown_position(self):
  m=WordModel([['a','b']]);self.assertEqual(decoder(m.state())([['a'],['<UNK>'],['b']])['bigram'],['a','<UNK>','b'])
 def test_segments(self):
  rr=[dict(book='NUM',block=i//2,token_id=f'X|NUM|1|{i}') for i in range(4)];self.assertEqual([len(r) for k,r in segments(rr)],[2,2])
 def test_permutation(self):
  c=[(('x',),list(range(12))),(('y',),[0])];a=permutations(c,0,1);self.assertEqual(a,permutations(c,0,1));self.assertEqual(sorted(a[0]),list(range(12)));self.assertEqual(a[1],[0]);self.assertEqual(permutations(c,0,0)[0],list(range(12)))
 def test_recovery_conservation(self):
  rr=[dict(target='a',unigram='b',bigram='a',candidates=['a','b']),dict(target='a',unigram='a',bigram='b',candidates=['a','b']),dict(target='a',unigram='<UNK>',bigram='<UNK>',candidates=['<UNK>'])];r=summarize(rr);self.assertEqual((r['net_gain'],r['wrong'],r['abstained']),(0,1,1))
