import unittest
from fractions import Fraction as F
from src.statistics.component_channel_graph import ComponentChannelGraph
from src.statistics.context_reading_graph import uniform_weights,ContextReadingGraph
BOOK={'x':['a'],'xx':['aa','b']}
def make(rate=0,book=BOOK,enabled=True):return ComponentChannelGraph(book,*uniform_weights(book),rate,enabled=enabled)
class Channel(unittest.TestCase):
 def test_empty(self):self.assertEqual(make().parse([])['total_weight'],1)
 def test_unknown(self):self.assertEqual(make().parse(['z'])['paths'],0)
 def test_zero_disallows_internal(self):self.assertEqual(make().parse(['xx'])['paths'],2)
 def test_positive_keeps_internal(self):self.assertEqual(make(F(3,100)).parse(['xx'])['paths'],3)
 def test_one_forbids_separators(self):self.assertEqual(make(1).parse(['x','x'])['paths'],0)
 def test_last_single_forced(self):self.assertEqual(make().parse(['x'])['total_weight'],1)
 def test_last_bigram(self):self.assertEqual(make().parse(['xx'])['selected_plaintext'],'b')
 def test_internal_factor(self):
  g=make(F(3,100),{'x':['a']});e,n=g.edges(['xx']);self.assertEqual(g.stream_mass(e,n,'aa'),F(17,36)*F(3,100))
 def test_observed_factor(self):self.assertEqual(make(F(3,100),{'x':['a']}).parse(['x','x'])['total_weight'],F(17,36)*F(97,100))
 def test_disabled_match(self):
  a=make(enabled=False).parse(['xx']);b=ContextReadingGraph(BOOK,*uniform_weights(BOOK)).parse(['xx']);a.pop('score_scope');b.pop('score_scope');self.assertEqual(a,b)
 def test_invalid_rate(self):
  for r in (True,-1,F(3,2),.03,'0'):
   with self.assertRaises(ValueError):make(r)
 def test_invalid_q(self):
  for q in (True,0,1,.5):
   with self.assertRaises(ValueError):ComponentChannelGraph(BOOK,*uniform_weights(BOOK),0,q)
 def test_invalid_component(self):
  b={'x':['abc']}
  with self.assertRaises(ValueError):make(book=b)
 def test_invalid_tokens(self):
  for q in ('x',[''],[1],None):
   with self.assertRaises(ValueError):make().parse(q)
 def test_invalid_enabled(self):
  with self.assertRaises(ValueError):make(enabled=1)
 def test_invalid_stream(self):
  g=make();e,n=g.edges(['x'])
  with self.assertRaises(ValueError):g.stream_mass(e,n,None)
 def test_multiple_component_no_cap(self):self.assertEqual(make(F(3,100),{'x':['a']}).parse(['xxx'])['total_weight'],(F(17,36)*F(3,100))**2)
 def test_exact_ties(self):
  b={'x':['a','b']};r=make(book=b).parse(['x']);self.assertEqual(r['best_paths'],2);self.assertFalse(r['unique_best_plaintext'])
 def test_context_cross_separator(self):
  b={'x':['a']};g=ComponentChannelGraph(b,{'a':F(2)},{('a','a'):F(3)},0);self.assertEqual(g.parse(['x','x'])['total_weight'],F(17,36)*6)
 def test_unknown_truth(self):
  g=make();e,n=g.edges(['x']);self.assertEqual(g.stream_mass(e,n,'b'),0)
if __name__=='__main__':unittest.main()