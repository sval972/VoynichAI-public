import unittest
from src.statistics.unit_expansion_dictionary_seeded import infer_seeded_forward
from src.statistics.unit_expansion_dictionary_forward import infer_forward


class SeedTests(unittest.TestCase):
    def test_empty_seed_equivalence(self):
        self.assertEqual(infer_seeded_forward([[0,1]],['ab','ba'],max_expansion=1),infer_forward([[0,1]],['ab','ba'],max_expansion=1))

    def test_restrict_correct_seed(self):
        r=infer_seeded_forward([[0,1]],['ab','ba'],max_expansion=1,initial_key={0:'a'})
        self.assertEqual(r['status'],'COMPLETE');self.assertEqual(r['solutions'],[[[0,'a'],[1,'b']]])

    def test_bound_seed_full_key(self):
        self.assertEqual(infer_seeded_forward([[0,1]],['ab'],initial_key={0:'a',1:'b'})['solutions'],[[[0,'a'],[1,'b']]])

    def test_wrong_seed_zero(self):
        r=infer_seeded_forward([[0,1]],['ab'],initial_key={0:'b'});self.assertEqual(r['status'],'COMPLETE');self.assertEqual(r['solutions'],[])

    def test_repeated_seed(self):
        self.assertEqual(infer_seeded_forward([[0,1,0]],['aba'],initial_key={0:'a'})['solutions'],[[[0,'a'],[1,'b']]])

    def test_future_value_collision(self):
        self.assertEqual(infer_seeded_forward([[0,1]],['aa'],max_expansion=1,initial_key={0:'a'})['solutions'],[])

    def test_no_unicode_normalization(self):
        self.assertEqual(infer_seeded_forward([[0]],['é'],initial_key={0:'e\u0301'})['solutions'],[])

    def test_seed_input_preserved(self):
        k={0:'a'};infer_seeded_forward([[0,1]],['ab'],initial_key=k);self.assertEqual(k,{0:'a'})

    def test_outside_domain(self):
        with self.assertRaises(ValueError):infer_seeded_forward([[0]],['a'],initial_key={1:'a'})

    def test_invalid_seed_values(self):
        for seed in [{0:''},{0:1},{0:'aaa'}]:
            with self.assertRaises(ValueError):infer_seeded_forward([[0]],['a'],max_expansion=2,initial_key=seed)

    def test_seed_injectivity(self):
        with self.assertRaises(ValueError):infer_seeded_forward([[0,1]],['ab'],initial_key={0:'a',1:'a'})

    def test_caps_remain_censored(self):
        self.assertEqual(infer_seeded_forward([[0,1]],['ab','ac'],initial_key={0:'a'},max_solutions=1)['status'],'CENSORED')
