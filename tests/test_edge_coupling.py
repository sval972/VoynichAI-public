import math,random,unittest
from collections import Counter
from src.statistics.edge_coupling import edges,joint_counts,mutual_information,summarize
from src.corpus.atomic_units import UnitMap
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

class EdgeTests(unittest.TestCase):
    def test_exact_tables(self):
        self.assertEqual(mutual_information({('a','x'):2,('a','y'):2,('b','x'):2,('b','y'):2}),0.)
        self.assertEqual(mutual_information({('a','x'):4,('b','y'):4}),1.)
        c={('a','x'):2,('a','y'):1,('b','y'):1}
        h=lambda ns:-sum(n/4*math.log2(n/4) for n in ns)
        self.assertAlmostEqual(mutual_information(c),h([3,1])+h([2,2])-h([2,1,1]))
    def test_relabel(self):
        c={('a','x'):4,('a','y'):2,('b','y'):5}
        self.assertAlmostEqual(mutual_information(c),mutual_information({(a+'1',b+'2'):n for (a,b),n in c.items()}))
    def test_no_cross_line(self):
        lines=[edges(['ab','cd','ef']),edges(['gh']),edges(['ij','kl']),edges([])]
        self.assertEqual(joint_counts(lines),Counter({('b','c'):1,('d','e'):1,('j','k'):1}))
    def test_atomic_codes(self):
        m=UnitMap.read(ROOT/'data/raw/E008_sources/STA-Eva_def.bit')
        a,b=edges(['ee','ch','iin'],m)
        self.assertEqual(a,[m.encode('ee')[0][-1],m.encode('ch')[0][-1]])
        self.assertEqual(b,[m.encode('ch')[0][0],m.encode('iin')[0][0]])
        self.assertTrue(all(len(u)==2 for u in a+b))
    def test_per_line_marginals(self):
        lines=[(['a','b','c'],['x','y','x']),(['z'],['q'])]
        c=joint_counts(lines,random.Random(17));original=joint_counts(lines)
        for axis in [0,1]:
            def margin(d):
                ans=Counter()
                for pair,n in d.items():ans[pair[axis]]+=n
                return ans
            self.assertEqual(margin(c),margin(original))
        self.assertEqual(c['z','q'],1)
        self.assertEqual(lines[0][1],['x','y','x'])
    def test_unshufflable(self):
        lines=[(['a'],['x']),([],[])]
        self.assertEqual(joint_counts(lines,random.Random(4)),joint_counts(lines))
    def test_negative_correction(self):
        s=summarize(.1,[.2,.4]);self.assertAlmostEqual(s['corrected_mi_bits'],-.2)
        self.assertAlmostEqual(s['permutation_mean_mc_se_bits'],.1)
    def test_invalid(self):
        for c in [{},{('a','x'):0},{('a','x'):-1},{('a','x'):.5}]:
            with self.assertRaises(ValueError):mutual_information(c)
        with self.assertRaises(ValueError):edges(['a',''])
        with self.assertRaises(ValueError):joint_counts([(['a'],[])])
        with self.assertRaises(ValueError):summarize(0,[0])
