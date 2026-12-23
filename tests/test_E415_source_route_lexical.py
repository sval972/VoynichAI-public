import unittest
from tools.E415_source_route_lexical import solve_routes
RULES=[dict(code='U0',spelling='0',source_line=1),dict(code='U1',spelling='00',source_line=2)]
class Alternatives(unittest.TestCase):
    def test_same_key_different_outputs(self):
        r=solve_routes(['000'],RULES,['AB','BA']);answers=[a for a in r['answers'] if dict(a['key'])=={'U0':'A','U1':'B'}];self.assertEqual({tuple(a['plaintext_words']) for a in answers},{('AB',),('BA',)});self.assertEqual(len(answers),2)
    def test_nonprefix(self):self.assertGreater(solve_routes(['000'],RULES,['AB'])['answer_count'],0)
    def test_no_match(self):self.assertTrue(solve_routes(['0'],RULES,['AB'])['no_match_certified'])
    def test_no_route(self):self.assertTrue(solve_routes(['1'],RULES,['A'])['no_match_certified'])
    def test_used_units(self):self.assertTrue(all(set(dict(a['key']))=={u for route in a['routes'] for u in route} for a in solve_routes(['000'],RULES,['A','AB','BA'])['answers']))
    def test_combination_cap(self):self.assertEqual(solve_routes(['000'],RULES,['AB','BA'],combination_cap=1)['status'],'CENSORED')
    def test_solution_cap(self):self.assertFalse(solve_routes(['000'],RULES,['AB','BA'],solution_cap=1)['unique_reading_certified'])
    def test_node_cap(self):self.assertFalse(solve_routes(['0'],RULES,['A'],node_cap=1)['no_match_certified'])
    def test_invalid(self):
        with self.assertRaises(ValueError):solve_routes(['0','0'],RULES,['A'])
