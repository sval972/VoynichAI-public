import unittest,copy
from src.statistics.partial_map_consensus import forecast_partial_disjunction as run
class ConsensusTests(unittest.TestCase):
    def call(self,maps,units=('x','y'),alphabet=('A','B','C'),scope=('x','y')):return run(list(units),maps,list(alphabet),list(scope))['positions']
    def test_explicit(self):self.assertEqual(self.call([{'x':'A'},{'x':'A','y':'B'}])[0]['emitted_character'],'A')
    def test_conflict(self):self.assertIsNone(self.call([{'x':'A'},{'x':'B'}])[0]['emitted_character'])
    def test_missing(self):self.assertIsNone(self.call([{'x':'A'},{'y':'B'}])[0]['emitted_character'])
    def test_unique_uncovered(self):
        p=self.call([{'x':'A'}],alphabet=('A','B'))[1];self.assertEqual(p['possible_values'],['B']);self.assertTrue(p['conditional_unique_uncovered']);self.assertIsNone(p['emitted_character'])
    def test_no_maps(self):self.assertEqual(self.call([])[0]['status'],'EMPTY_MODEL')
    def test_empty_map(self):self.assertEqual(self.call([{}])[0]['possible_values'],['A','B','C'])
    def test_duplicate_maps(self):self.assertEqual(self.call([{'x':'A'}]),self.call([{'x':'A'},{'x':'A'}]))
    def test_variable_scopes(self):self.assertEqual(self.call([{'x':'A'},{'y':'B'}])[0]['possible_values'],['A','C'])
    def test_unused_value_not_forbidden(self):self.assertEqual(self.call([{'x':'A'}])[1]['possible_values'],['B','C'])
    def test_unknown_probe(self):
        with self.assertRaises(ValueError):self.call([{}],units=('z',))
    def test_excess_scope(self):
        with self.assertRaises(ValueError):self.call([{}],alphabet=('A',))
    def test_collision(self):
        with self.assertRaises(ValueError):self.call([{'x':'A','y':'A'}])
    def test_bad_character(self):
        with self.assertRaises(ValueError):self.call([{'x':'Z'}])
    def test_outside_map_scope(self):
        with self.assertRaises(ValueError):self.call([{'z':'A'}])
    def test_codepoints(self):self.assertEqual(self.call([{'x':'א'}],alphabet=('א','ב'))[0]['emitted_character'],'א')
    def test_no_mutation(self):
        m=[{'x':'A'}];old=copy.deepcopy(m);self.call(m);self.assertEqual(m,old)
