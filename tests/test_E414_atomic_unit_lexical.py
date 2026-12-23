import unittest
from tools.E414_atomic_unit_lexical import solve_units
class Atomic(unittest.TestCase):
    def test_identifiers(self):self.assertEqual(solve_units([['A1','Q1']],['AB'])['key_count'],1)
    def test_repeated(self):self.assertEqual(solve_units([['A1','A1']],['AB','AA'])['literal_outputs'],[['AA']])
    def test_injective(self):self.assertEqual(solve_units([['A1','Q1']],['AA'])['key_count'],0)
    def test_domains(self):self.assertEqual(solve_units([['A1','Q1']],['AB','BA','AA'])['root_domains'],[['AB','BA']])
    def test_solution_cap(self):self.assertEqual(solve_units([['A1']],['A','B'],solution_cap=1)['status'],'CENSORED')
    def test_node_cap(self):self.assertFalse(solve_units([['A1']],['A','B'],node_cap=1)['no_match_certified'])
    def test_invalid(self):
        for q in [[],[['']],['A1'],[['A1'],['A1']]]:
            with self.assertRaises(ValueError):solve_units(q,['A'])
    def test_raw_inverse(self):
        r=solve_units([['A1','Q1']],['AB']);inverse={p:u for u,p in r['unit_encoding']};self.assertEqual(r['keys'],[[[inverse[p],c] for p,c in k] for k in r['raw_result']['partial_keys']])
