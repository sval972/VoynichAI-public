import unittest
from src.statistics.unit_table_propagation import solve


class TablePropagationTests(unittest.TestCase):
    def test_empty(self):self.assertEqual(solve([],[])['partial_keys'],[[]])
    def test_no_words(self):self.assertEqual(solve(['x'],[])['partial_keys'],[])
    def test_injection_not_surjection(self):self.assertEqual(len(solve(['x'],['a','b','c'])['partial_keys']),3)
    def test_repetition(self):self.assertEqual(solve(['xx'],['ab','aa'])['partial_keys'],[[['x','a']]])
    def test_conflict(self):self.assertEqual(solve(['xx','xy'],['aa'])['partial_keys'],[])
    def test_shared(self):self.assertEqual(solve(['xx','xy'],['aa','ab'])['partial_keys'],[[['x','a'],['y','b']]])
    def test_permutation(self):self.assertEqual(len(solve(['xy','yx'],['ab','ba'])['partial_keys']),2)
    def test_duplicates(self):self.assertEqual(solve(['x','x'],['a','a'])['partial_keys'],[[['x','a']]])
    def test_solution_cap(self):self.assertEqual(solve(['x'],['a','b'],solution_cap=1)['status'],'CENSORED_SOLUTIONS')
    def test_node_cap(self):self.assertEqual(solve(['x'],['a','b'],node_cap=1)['status'],'CENSORED_NODES')
    def test_table_cap(self):self.assertEqual(solve(['x'],['a','b'],table_row_cap=1)['status'],'CENSORED_TABLE_ROWS')
    def test_invalid(self):
        for q,d in [([''],['a']),([1],['a']),(['a'],[None])]:
            with self.assertRaises(ValueError):solve(q,d)
    def test_invalid_caps(self):
        for key,value in [('node_cap',True),('solution_cap',0),('table_row_cap',-1),('seconds',float('nan')),('seconds',float('inf'))]:
            with self.assertRaises(ValueError):solve(['x'],['a'],**{key:value})
    def test_literal_unicode(self):self.assertEqual(solve(['x'],['á','a\u0301'])['partial_keys'],[[['x','á']]])


if __name__=='__main__':unittest.main()
