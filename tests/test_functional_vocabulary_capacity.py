import itertools,unittest
from src.statistics.functional_vocabulary_capacity import assess_capacity
class CapacityTests(unittest.TestCase):
    def test_all_small_functions(self):
        for n in range(4):
            words=[chr(97+i) for i in range(n)]
            for t in range(1,5):
                targets=[str(i) for i in range(t)];outputs=[set(v) for v in itertools.product(targets,repeat=n)]
                for mask in range(1<<t):
                    observed=[targets[i] for i in range(t) if mask>>i&1];can_cover=any(set(observed)<=v for v in outputs);excluded=assess_capacity(words,observed)['status']=='EXCLUDED_FIXED_FUNCTIONAL_VOCABULARY';self.assertEqual(excluded,not can_cover)
    def test_duplicate_occurrences_do_not_increase_capacity(self):
        r=assess_capacity(['a','a','b'],['x','x','y','z']);self.assertEqual(r['plaintext_types'],2);self.assertEqual(r['type_capacity_deficit'],1)
    def test_no_normalization(self):self.assertEqual(assess_capacity(['a'],['\u00e9','e\u0301'])['observed_types'],2)
    def test_admitted_case_is_not_a_fit(self):self.assertEqual(assess_capacity(['a','b'],['xxxx'])['status'],'NOT_EXCLUDED_BY_CARDINALITY')
    def test_invalid_inputs(self):
        for a,b in [([''],['x']),('a',['x']),(['a'],[None]),([1],['x'])]:
            with self.assertRaises(ValueError):assess_capacity(a,b)
if __name__=='__main__':unittest.main()
