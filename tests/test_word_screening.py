import unittest
from fractions import Fraction
from math import log2
from src.statistics.word_screening import ScreeningModel, triples, key, KINDS, summarize

class WordScreeningTests(unittest.TestCase):
    def row(self, x='a', y='a', word=('a',)):
        return dict(c=(1,1,'THIRD'), w=word, e=word[-1], x=x, y=y)

    def test_exact_hierarchy(self):
        rows = [self.row(), self.row(y='b'), self.row(x='b')]
        model = ScreeningModel(rows, ('a','b'))
        base = [Fraction(5,8),Fraction(3,8)]
        reference = base
        for kind in ('CTX','EDGE','LEX','STATE'):
            count = [2,1] if kind != 'STATE' else [1,1]
            reference = [(n+20*p)/(sum(count)+20) for n,p in zip(count,reference)]
            actual = model.probabilities(kind, rows[0])
            for a,b in zip(actual,reference):
                self.assertAlmostEqual(a,float(b),places=14)
            self.assertEqual(sum(reference),1)

    def test_unknown_backoff(self):
        model = ScreeningModel([self.row()], ('a','b'))
        unseen = self.row(x='b',word=('b',))
        self.assertEqual(model.probabilities('STATE',unseen),model.probabilities('LEX',unseen))
        self.assertEqual(model.probabilities('LEX',unseen),model.probabilities('EDGE',unseen))

    def test_counts_do_not_change_with_evaluation(self):
        model = ScreeningModel([self.row()], ('a','b'))
        before = model.snapshot()
        for k in KINDS:
            model.probabilities(k,self.row(x='b',y='b'))
        self.assertEqual(before,model.snapshot())

    def test_barriers_and_indices(self):
        self.assertEqual(list(triples([['a'],['b']])),[])
        rows = list(triples([['a'],['b'],['a'],['b']]))
        self.assertEqual([r['index'] for r in rows],[2,3])
        self.assertEqual([r['c'][-1] for r in rows],['THIRD','LAST'])
        with self.assertRaises(ValueError):
            list(triples([['a'],[],['b']]))

    def test_normalization_all_contexts(self):
        model = ScreeningModel([self.row(),self.row(x='b',y='b')], ('a','b','c'))
        for w in [('a',),('b',),('a','c')]:
            for x in 'abc':
                for kind in KINDS:
                    self.assertAlmostEqual(sum(model.probabilities(kind,self.row(x=x,word=w))),1,places=14)

    def test_balanced_local_and_persistent_controls(self):
        gains = []
        for persistent in (False,True):
            rows=[]
            for x in 'ab':
                for y in 'ab':
                    if not persistent or x==y:
                        rows.extend([self.row(x,y)]*100)
            model = ScreeningModel(rows, ('a','b'))
            gain=sum(log2(model.probabilities('STATE',r)['ab'.index(r['y'])]/
                          model.probabilities('LEX',r)['ab'.index(r['y'])]) for r in rows)/len(rows)
            gains.append(gain)
        self.assertAlmostEqual(gains[0],0,places=14)
        self.assertGreater(gains[1],.8)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            ScreeningModel([], ('a','b'))
        with self.assertRaises(ValueError):
            ScreeningModel([self.row(y='z')], ('a','b'))
        with self.assertRaises(ValueError):
            ScreeningModel([self.row()], ('a','a'))

    def test_group_summary_and_reproducibility(self):
        rows=[dict(group=g,fold=i,p={k:.5 for k in KINDS},support={k:0 for k in KINDS})
              for i,g in enumerate(('g1','g2'))]
        first=summarize(rows,replicates=20)
        self.assertEqual(first,summarize(rows,replicates=20))
        self.assertEqual(first['gains']['state_over_lex']['equal_group'],0)

if __name__ == '__main__':
    unittest.main()
