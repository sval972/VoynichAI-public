import unittest
from fractions import Fraction as F
from itertools import product
from tools.E244_literal_forward_oracle import numeric,literal_edges
from src.statistics.length_conditioned_channel_graph import LengthConditionedChannelGraph
BOOK={'x':['a','b'],'xx':['aa','b'],'y':['c'],'xy':['ac']}
W={p:F(i+1,7) for size in (1,2,3) for i,p in enumerate(product('abc',repeat=size))}
def graph(rate):return LengthConditionedChannelGraph(BOOK,{p[0]:v for p,v in W.items() if len(p)==1},{p:v for p,v in W.items() if len(p)==2},rate,{p:v for p,v in W.items() if len(p)==3})
class LiteralForward(unittest.TestCase):
    def compare(self,tokens,rate,length=None):
        g=graph(rate);r=g.parse(tokens) if length is None else g.parse_length(tokens,length);edges,n=g.edges(tokens);targets=['abc',r['selected_plaintext']];tm=[F(0) if t is None or length is not None and len(t)!=length else g.stream_mass(edges,n,t) for t in targets];self.assertEqual(numeric(BOOK,tokens,rate,W,targets,length),(r['paths'],r['total_weight'],r['best_path_weight'],r['best_paths'],tm))
    def test_original_literals_unrestricted(self):
        for tokens in ([],['x'],['xx'],['xxy'],['x','y'],['xx','x']):self.compare(tokens,F(3,100))
    def test_supplied_lengths(self):
        for tokens in ([],['xx'],['xxy'],['x','y']):
            for L in range(7):self.compare(tokens,F(3,100),L)
    def test_zero_loss(self):
        for L in (None,0,1,2,3):self.compare(['xx','y'],F(0),L)
    def test_full_loss(self):
        for tokens in (['xxx'],['x','y']):self.compare(tokens,F(1))
    def test_unknown(self):self.compare(['z'],F(3,100))
    def test_empty_length_identity(self):self.compare([],F(3,100),0)
    def test_invalid_length(self):
        for L in (True,-1,.5):
            with self.assertRaises(ValueError):numeric(BOOK,['x'],F(0),W,['a'],L)
    def test_independent_edges_match_every_literal(self):
        for tokens in ([],['x'],['xx'],['xxy'],['xx','x','y']):
            for r in (F(0),F(3,100),F(1)):
                a,n=literal_edges(BOOK,tokens,r);b,m=graph(r).edges(tokens);self.assertEqual((n,[sorted(es) for es in a]),(m,[sorted(es) for es in b]))
if __name__=='__main__':unittest.main()
