import unittest
from fractions import Fraction as F
from itertools import product
from tools.E235_normalized_character_helpers import scaled_tables
from src.statistics.sparse_trigram_channel_graph import SparseTrigramChannelGraph

class CharacterScaling(unittest.TestCase):
    def tables(self):return ({'a':F(4,5),'b':F(6,5)},{('a','a'):F(7,4),('a','b'):F(1,4),('b','a'):F(1),('b','b'):F(1)},{p:F(1) for p in product('ab',repeat=3)})
    def graph(self,scale):
        a,b,c=scaled_tables(*self.tables(),scale)
        return SparseTrigramChannelGraph({'x':['a'],'xx':['aa','b']},a,b,F(0),c,enabled=False)
    def test_exact_identity(self):self.assertEqual(scaled_tables(*self.tables(),1),self.tables())
    def test_no_input_mutation(self):
        t=self.tables();old=[dict(x) for x in t];scaled_tables(*t,F(1,2));self.assertEqual(list(t),old)
    def test_normalized_rows(self):
        a,b,c=scaled_tables(*self.tables(),F(1,2));self.assertEqual(sum(a.values()),1)
        for x in 'ab':self.assertEqual(sum(b[x,y] for y in 'ab'),1)
        for x,y in product('ab',repeat=2):self.assertEqual(sum(c[x,y,z] for z in 'ab'),1)
    def test_factor_per_emitted_character(self):
        for h in ('','a','aa'):
            for p in ('','a','aa','aaa'):
                w,last=self.graph(1).history_factor(h,p);v,other=self.graph(F(1,2)).history_factor(h,p)
                self.assertEqual((v,other),(w/F(2)**len(p),last))
    def test_sum_all_paths_literal_target(self):
        a=self.graph(1);b=self.graph(F(1,2));ea,n=a.edges(['xx']);eb,m=b.edges(['xx']);self.assertEqual(ea,eb)
        for target in ('aa','b'):self.assertEqual(b.stream_mass(eb,m,target),a.stream_mass(ea,n,target)/F(2)**len(target))
    def test_best_reading_changes(self):
        self.assertEqual(self.graph(1).parse(['xx'])['selected_plaintext'],'aa');self.assertEqual(self.graph(F(1,2)).parse(['xx'])['selected_plaintext'],'b')
    def test_best_path_not_combined_mode(self):
        g=self.graph(F(1,2));r=g.parse(['xx']);e,n=g.edges(['xx']);self.assertGreater(g.stream_mass(e,n,'aa'),r['selected_stream_weight'])
    def test_empty_identity(self):self.assertEqual(self.graph(F(1,2)).parse([])['total_weight'],1)
    def test_unknown_refusal(self):self.assertEqual(self.graph(F(1,2)).parse(['z'])['paths'],0)
    def test_fixed_length_rank_invariant(self):
        for scale in (F(1,23),F(23)):
            a=self.graph(1);b=self.graph(scale)
            self.assertEqual(b.history_factor('','ab')[0]/b.history_factor('','ba')[0],a.history_factor('','ab')[0]/a.history_factor('','ba')[0])
    def test_invalid_scale(self):
        for x in (True,0,-1,.5,None):
            with self.assertRaises(ValueError):scaled_tables(*self.tables(),x)
    def test_invalid_weights(self):
        for x in (True,0,-1,.5):
            t=self.tables();t[0]['a']=x
            with self.assertRaises(ValueError):scaled_tables(*t,F(1,2))

if __name__=='__main__':unittest.main()
