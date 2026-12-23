import unittest,itertools,random
from src.statistics.sparse_expansion_tables import decide_sparse_tables

class SparseExpansionTests(unittest.TestCase):
    def solve(self,groups,**kw):return decide_sparse_tables([0,1,2],list('abc'),groups,**kw)
    def test_unary_padding(self):
        r=self.solve([[[[0,'a']]]],max_expanded_units=0);self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(r['full_sparse_key'],[[0,'a'],[1,'b'],[2,'c']]);self.assertEqual(r['witness']['full_completion_count'],110)
    def test_only_one_double_allowed(self):
        g=[[[[0,'aa']]],[[[1,'bb']]]];r=self.solve(g);self.assertEqual(r['status'],'IMPOSSIBLE');self.assertEqual(r['parent_status'],'NOT_INFERRED')
    def test_original_row_transport(self):
        g=[[[[0,'aa'],[1,'bb']],[[1,'bc']]]];r=self.solve(g);self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(r['witness']['chosen_input_row_indices'],[1]);self.assertEqual(sum(len(v)==2 for u,v in r['full_sparse_key']),1)
    def test_unsupported_not_impossible(self):
        r=decide_sparse_tables([0,1,2],['a','b'],[[[[0,'a']]]]);self.assertEqual(r['status'],'UNSUPPORTED');self.assertEqual(r['parent_status'],'NOT_INFERRED')
    def test_wildcards_and_empty(self):
        self.assertEqual(self.solve([[[]]])['status'],'POSSIBLE');self.assertEqual(self.solve([[]])['status'],'IMPOSSIBLE');self.assertEqual(self.solve([])['status'],'POSSIBLE')
    def test_base_constraints(self):
        self.assertEqual(self.solve([[[]]],base_bindings=[[2,'ab']],max_expanded_units=0)['status'],'IMPOSSIBLE');r=self.solve([[[]]],base_bindings=[[2,'ab']]);self.assertEqual(dict(r['full_sparse_key'])[2],'ab')
    def test_honest_censor(self):
        r=self.solve([[[[0,'a']]],[[[1,'b']]]],max_nodes=1);self.assertEqual(r['status'],'UNKNOWN_CENSORED');self.assertEqual(r['parent_status'],'NOT_INFERRED')
    def test_validation(self):
        for g in [[[[[0,'a'],[1,'a']]]],[[[[0,'aaa']]]],[[[[7,'a']]]]]:
            with self.assertRaises(ValueError):self.solve(g)
        with self.assertRaises(ValueError):self.solve([],max_expanded_units=True)
    def test_l1_and_unseen_atoms(self):
        r=self.solve([[[[2,'c']]]],max_codeword_length=1);self.assertEqual(r['status'],'POSSIBLE');self.assertTrue(all(len(v)==1 for u,v in r['full_sparse_key']))
    def test_small_exhaustive_random_tables(self):
        rng=random.Random(637);pool=list('abc')+[a+b for a in 'abc' for b in 'abc'];keys=[dict(enumerate(v)) for v in itertools.permutations(pool,3)];rows=[[],[[0,'a']],[[1,'bb']],[[2,'c']],[[0,'aa'],[1,'bb']],[[0,'b'],[2,'a']]]
        for i in range(60):
            groups=[rng.sample(rows,rng.randrange(5)) for j in range(1+i%4)]
            for K in [0,1]:
                expected=any(sum(len(v)==2 for v in k.values())<=K and all(any(all(k[u]==v for u,v in row) for row in g) for g in groups) for k in keys)
                r=self.solve(groups,max_expanded_units=K);self.assertEqual(r['status'],'POSSIBLE' if expected else 'IMPOSSIBLE')

if __name__=='__main__':unittest.main()
