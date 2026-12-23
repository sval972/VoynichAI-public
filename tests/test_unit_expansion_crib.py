import unittest,itertools
from src.statistics.unit_expansion_crib import solve_cribs

class CribTests(unittest.TestCase):
    def test_known_complex_key(self):
        r=solve_cribs([[0],[1],[0,1]],['ab','c','abc'])
        self.assertEqual(r['solutions'],[[[0,'ab'],[1,'c']]])
    def test_ambiguous_partition(self):
        self.assertEqual(solve_cribs([[0,1]],['abc'])['solutions_found'],2)
    def test_repeated_unit(self):
        self.assertEqual(solve_cribs([[0,0]],['abab'])['solutions'],[[[0,'ab']]])
    def test_injective(self):self.assertEqual(solve_cribs([[0,1]],['aa'])['solutions_found'],0)
    def test_forbidden_true(self):
        self.assertEqual(solve_cribs([[0]],['ab'],forbidden={0:['ab']})['solutions_found'],0)
    def test_caps(self):
        for kwargs in [dict(max_nodes=1),dict(max_solutions=1)]:
            r=solve_cribs([[0,1]],['abc'],**kwargs)
            self.assertEqual(r['status'],'CENSORED');self.assertFalse(r['model_unique_key'])
    def test_wrong_crib_can_be_unique(self):
        r=solve_cribs([[0],[1]],['x','y'])
        self.assertTrue(r['model_unique_key'])
        self.assertEqual(r['solutions'],[[[0,'x'],[1,'y']]])
    def test_no_normalization(self):
        self.assertEqual(solve_cribs([[0],[0]],['a b','ab'])['solutions_found'],0)
    def test_invalid(self):
        for encoded,text in [([],[]),([[True]],['a']),([[0]],['']),([[]],['a'])]:
            with self.assertRaises(ValueError):solve_cribs(encoded,text)
    def test_exhaustive_toy_truth_sets(self):
        values=['a','b','ab','ba']
        encoded=[[0,1],[1,0],[0,0]]
        for a,b in itertools.permutations(values,2):
            texts=[a+b,b+a,a+a];expected=[]
            # All length<=2 expansions from all substrings of the literal cribs.
            domain=sorted({s[i:j] for s in texts for i in range(len(s))
                           for j in range(i+1,min(i+2,len(s))+1)})
            for x,y in itertools.permutations(domain,2):
                if [x+y,y+x,x+x]==texts:expected.append([[0,x],[1,y]])
            actual=solve_cribs(encoded,texts,max_expansion=2)
            self.assertEqual(actual['status'],'COMPLETE')
            self.assertEqual(sorted(actual['solutions']),sorted(expected))

if __name__=='__main__':unittest.main()
