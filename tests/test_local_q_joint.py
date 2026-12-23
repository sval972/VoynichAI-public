import itertools
import unittest
from fractions import Fraction as F
from src.statistics.local_q_joint import prepare,score,expectations,draw,digest,summarize

def ledger(lines):
    result=[]
    for j,flags in enumerate(lines):
        for i,q in enumerate(flags,1):
            result.append(dict(page='f1r',locus='f1r.'+str(j+1),group='f1',index=i,base=['a'],y=False,q=bool(q),
                excluded=False,role='SECOND' if i==1 else ('LAST' if i==len(flags) else 'INTERIOR')))
    return result

class LocalQJointTests(unittest.TestCase):
    def test_exact_mean_exhaustive_different_cells(self):
        plan=prepare(ledger([[1,1],[1,0],[0,1],[0,0]]))
        means=expectations(plan)
        values=[]
        for left in itertools.combinations(range(4),2):
            for right in itertools.combinations(range(4),2):
                bits=[0]*8
                for c,chosen in zip(plan['cells'],(left,right)):
                    for i in chosen:
                        bits[c['slots'][i]]=1
                values.append(score(plan,bits)['all_pairs'])
        self.assertEqual(means['all_pairs'],F(sum(values),len(values)))
        self.assertEqual(means['all_pairs'],1)
        self.assertEqual(score(plan,plan['original'])['all_pairs'],1)

    def test_same_cell_without_replacement(self):
        plan=prepare(ledger([[0,1,1,0],[0,0,0,0]]))
        variable=next(c for c in plan['cells'] if c['variable'])
        self.assertEqual((variable['n'],variable['k']),(4,2))
        scores=[]
        for chosen in itertools.combinations(variable['slots'],2):
            bits=[0]*8
            for i in chosen:
                bits[i]=1
            scores.append(score(plan,bits)['all_pairs'])
        self.assertEqual(expectations(plan)['all_pairs'],F(sum(scores),6))
        self.assertEqual(expectations(plan)['all_pairs'],F(1,3))

    def test_local_and_clustered_controls(self):
        balanced=prepare(ledger([[1,1],[1,0],[0,1],[0,0]]))
        clustered=prepare(ledger([[1,1],[1,1],[0,0],[0,0]]))
        self.assertEqual(score(balanced,balanced['original'])['all_pairs']-expectations(balanced)['all_pairs'],0)
        self.assertGreater(score(clustered,clustered['original'])['all_pairs']-expectations(clustered)['all_pairs'],0)

    def test_references_preserve_margins_and_are_reproducible(self):
        plan=prepare(ledger([[1,1],[1,0],[0,1],[0,0]]))
        for seed in range(20):
            bits=draw(plan,seed)
            self.assertEqual(bits,draw(plan,seed))
            for c in plan['cells']:
                self.assertEqual(sum(bits[i] for i in c['slots']),c['k'])
            self.assertEqual(digest(bits),digest(draw(plan,seed)))

    def test_line_barriers_and_invalid_indices(self):
        rows=ledger([[1,1],[1,1]])
        plan=prepare(rows)
        self.assertEqual(score(plan,plan['original'])['all_pairs'],2)
        rows[1]['index']=3
        with self.assertRaises(ValueError):
            prepare(rows)

    def test_deterministic_and_inclusive_ties(self):
        plan=prepare(ledger([[1,1],[0,0]]))
        observed=score(plan,plan['original']);expected=expectations(plan)
        result=summarize(observed,expected,[observed]*3)
        self.assertEqual(F(result['all_pairs']['two_sided_rank']),1)
        fixed=prepare(ledger([[0,0],[0,0]]))
        self.assertEqual(draw(fixed,12),fixed['original'])
        self.assertEqual(expectations(fixed)['all_pairs'],0)

if __name__=='__main__':
    unittest.main()
