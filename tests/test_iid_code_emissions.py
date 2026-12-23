import unittest
from fractions import Fraction as F
from itertools import product
from src.statistics.iid_code_emissions import rejection_conditioned,finite_fuse,derive_emissions
from src.statistics.iid_emission_channel_graph import IIDEmissionChannelGraph
from src.statistics.sparse_trigram_channel_graph import SparseTrigramChannelGraph

BOOK={'x':['a','b'],'y':['b'],'xx':['aa','b'],'xy':['ab']}
EM={('x','a'):F(1),('x','b'):F(1,2),('y','b'):F(1,3),('xx','b'):F(1,6),('xx','aa'):F(1),('xy','ab'):F(1)}
def make(enabled=True,emission_enabled=True,emissions=None):
    return IIDEmissionChannelGraph(BOOK,dict(a=F(1),b=F(1)),{p:F(1) for p in product('ab',repeat=2)},F(3,100),emissions=EM if emissions is None else emissions,enabled=enabled,emission_enabled=emission_enabled)
def rows():
    u=[dict(active=True,code='unigram_'+t+'_'+a,plaintext=a,ciphertext='x' if a=='a' else t) for a in 'ab' for t in ('A','B')]
    b=[dict(active=True,prefix_code='prefix_'+t+'_'+a,suffix_code='suffix_'+v+'_'+c,plaintext=a+c,ciphertext=t+a+v+c,v2_safe=t=='A') for a,c in product('ab',repeat=2) for t,v in product(('A','B'),repeat=2)]
    return u,b

class IIDEmissions(unittest.TestCase):
    def test_rejection_normalizes(self):
        p,A=rejection_conditioned({'x':F(1,4),'y':F(1,2),'z':F(1,4)},{'x','y'});self.assertEqual(A,F(3,4));self.assertEqual(p,{'x':F(1,3),'y':F(2,3)})
    def test_fuse_one_is_raw(self):
        r={'x':F(1,4),'y':F(3,4)};self.assertEqual(finite_fuse(r,{'x'},1),r)
    def test_fuse_tail_and_sum(self):
        r={'x':F(1,4),'y':F(3,4)}
        for n in (2,3,10):
            p=finite_fuse(r,{'x'},n);self.assertEqual(sum(p.values()),1);self.assertEqual(p['y'],F(3,4)**n)
    def test_all_safe_fuse(self):self.assertEqual(finite_fuse({'a':F(1)}, {'a'},3),{'a':F(1)})
    def test_no_safe_rejected(self):
        with self.assertRaises(ValueError):rejection_conditioned({'a':F(1)},set())
    def test_invalid_raw(self):
        for r in ({'a':.5},{'a':True},{'a':F(2)},{'a':F(0)}):
            with self.assertRaises(ValueError):rejection_conditioned(r,{'a'})
    def test_invalid_retry(self):
        for n in (0,-1,True,1.5):
            with self.assertRaises(ValueError):finite_fuse({'a':F(1)},{'a'},n)
    def test_alias_sum_and_conditioning(self):
        b,e,A=derive_emissions(*rows(),{'A':1,'B':3});self.assertEqual(e['x','a'],1)
        for p in ('aa','ab','ba','bb'):self.assertEqual(A[p],F(1,4));self.assertEqual(e['AaB'+p[1],p] if p[0]=='a' else e['AbB'+p[1],p],F(3,4))
    def test_incomplete_tables(self):
        u,b=rows()
        with self.assertRaises(ValueError):derive_emissions(u[:-1],b,{'A':1,'B':3})
    def test_duplicate_choices(self):
        u,b=rows()
        with self.assertRaises(ValueError):derive_emissions(u+[u[0]],b,{'A':1,'B':3})
    def test_disabled_emission_matches_old(self):
        g=make(emission_enabled=False);old=SparseTrigramChannelGraph(BOOK,g.start,g.transition,g.rate)
        a=g.parse(['xxxx','y']);b=old.parse(['xxxx','y']);a.pop('score_scope');b.pop('score_scope');self.assertEqual(a,b)
    def test_exact_edge_emission(self):
        g=make(enabled=False);e,n=g.edges(['x']);self.assertEqual(set(e[0]),{(1,'a',F(1)),(1,'b',F(1,2))});self.assertEqual(e[1],[(2,'',F(1))])
    def test_preserves_possible_paths(self):self.assertEqual(make().parse(['xxxx'])['paths'],make(emission_enabled=False).parse(['xxxx'])['paths'])
    def test_invalid_emission_rows(self):
        e=dict(EM);e['x','b']=F(3,4)
        with self.assertRaises(ValueError):make(emissions=e)
    def test_missing_emission(self):
        e=dict(EM);e.pop(('x','b'))
        with self.assertRaises(ValueError):make(emissions=e)
    def test_empty_and_unknown(self):self.assertEqual(make().parse([])['total_weight'],1);self.assertEqual(make().parse(['z'])['paths'],0)

if __name__=='__main__':unittest.main()
