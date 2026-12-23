import unittest
from tools.E407_indexed_block_solver import solve
class Indexed(unittest.TestCase):
    def test_truth(self):
        r=solve(['\ue000x\ue001yz\ue000x'],['ABA'],3)
        self.assertIn([['\ue000x','A'],['\ue001yz','B']],[s['key'] for s in r['solutions']])
    def test_repeat(self):self.assertFalse(solve(['xx'],['AB'],1)['solutions'])
    def test_no_normalization(self):self.assertEqual(solve(['xy'],['\u00e9','e\u0301'],2)['dictionary_types'],2)
    def test_malformed(self):
        with self.assertRaises(ValueError):solve(['x','x'],['A'],3)
    def test_alias(self):
        r=solve(['qxyqxy'],['AA','BB'],3);self.assertFalse(r['unique_only_if_complete']);self.assertGreaterEqual(r['solution_count_found'],2)
