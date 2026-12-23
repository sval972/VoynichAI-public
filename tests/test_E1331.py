import math
import unittest
from itertools import product

from tests import test_E1330 as fixtures
from tools import E1331 as s


class SignChoiceStoppingTests(unittest.TestCase):
    def setUp(self):
        owned = fixtures.MatchedEventMassTests()
        owned.setUp()
        self.snapshot,self.fit = owned.snapshot,owned.fit
        self.weights = {c:s.role.role_fit(self.snapshot,p,None) for c,p in self.fit['models'].items()}

    def test_factors_keep_exact_donor_probabilities(self):
        pro = s.prepare(self.snapshot,self.fit,self.weights,False,None)
        ref = s.prepare(self.snapshot,self.fit,self.weights,True,None)
        c = 'A'
        broad = pro[s.role.ROLE][c][0]
        full = pro[s.prior.CONT][c][0]
        h = ('a','b')
        for model,choice,stop in ((s.CHOICE,full,broad),(s.STOPPING,broad,full)):
            law = pro[model][c][0]
            row = law.row(h)
            self.assertEqual(row,ref[model][c][0].row(h))
            self.assertEqual(sum(row.values()),1)
            self.assertEqual(law.first,broad.first)
            self.assertEqual(law.row(('a',' ')),broad.row(('a',' ')))
            for unit in (' ',s.role.EOS):
                self.assertEqual(row[unit],stop.row(h)[unit])
            self.assertEqual(row['a']/row['b'],choice.row(h)['a']/choice.row(h)['b'])
        self.assertNotEqual(pro[s.CHOICE][c][0].row(h),pro[s.STOPPING][c][0].row(h))

    def test_normalizers_reproduce_all_spellings_at_fixed_lengths(self):
        pro = s.prepare(self.snapshot,self.fit,self.weights,False,None)
        ref = s.prepare(self.snapshot,self.fit,self.weights,True,None)
        tails = [''.join(word)+' '+last for word in product('ab',repeat=2) for last in 'ab']
        record = dict(tail=tails[0],K=3,observed_glyphs=3)
        for model in s.MODELS:
            law,engine,k = pro[model]['A']
            want = math.log(math.fsum(math.exp(s.role.spelling.score(law,k,x,3)['conditional_tail_log_probability'])
                                      for x in tails))
            for tables,audit in ((pro,False),(ref,True)):
                _,_,shape = s.original.previous.score_line(record,tables[model],audit)
                self.assertAlmostEqual(shape['A'],want,places=12)


if __name__=='__main__':
    unittest.main()
