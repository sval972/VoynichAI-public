import unittest,itertools
from src.statistics.domain_transfer import segments,orders,summarize
from src.models.known_key_context import WordModel,decode
from src.models.context_path_reference import decoder
class DomainTests(unittest.TestCase):
 def test_empty(self):self.assertEqual(segments([]),[])
 def test_gap_cap(self):
  r=[dict(paragraph_id='p',ordinal=i) for i in range(35)]+[dict(paragraph_id='p',ordinal=40),dict(paragraph_id='q',ordinal=0)];self.assertEqual([len(c) for c in segments(r)],[32,3,1,1])
 def test_orders(self):
  c=[list(range(32)),[1],list(range(7))];self.assertEqual(orders(c,0,0),[list(range(len(x))) for x in c]);self.assertEqual(orders(c,0,3),orders(c,0,3));self.assertNotEqual(orders(c,0,1),orders(c,1,1))
  for o,x in zip(orders(c,1,5),c):self.assertEqual(sorted(o),list(range(len(x))))
 def test_metrics(self):
  r=[dict(target='a',candidates=['a','b'],unigram='b',bigram='a'),dict(target='c',candidates=['d'],unigram='d',bigram='d'),dict(target='e',candidates=['<UNK>'],unigram='<UNK>',bigram='<UNK>')];s=summarize(r);self.assertEqual((s['target_present'],s['singleton_wrong'],s['net_gain']),(1,1,1));self.assertEqual((s['bigram_correct'],s['bigram_wrong'],s['bigram_abstained']),(1,1,1))
 def test_exact_context(self):
  m=WordModel([['a','b'],['b','a']]);ref=decoder(m.state())
  for choices in itertools.product([['a'],['a','b'],['<UNK>']],repeat=3):self.assertEqual(decode(m,list(choices)),ref(list(choices)))
if __name__=='__main__':unittest.main()
