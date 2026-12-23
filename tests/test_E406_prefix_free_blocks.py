import unittest
from tools.E406_prefix_free_blocks import segmentations,extend,parse,solve

class Blocks(unittest.TestCase):
    def test_compositions(self):
        self.assertEqual(segmentations('xyz',2),[('x','y','z'),('x','yz'),('xy','z')])
    def test_prefix_refusal(self):
        self.assertIsNone(extend(['x','xy'],'AB',{}))
    def test_injective_refusal(self):
        self.assertIsNone(extend(['x','y'],'AA',{}))
    def test_repeat_refusal(self):
        self.assertIsNone(extend(['x','x'],'AB',{}))
    def test_compound_key(self):
        r=solve(['xyxy'],['AA'],2)
        self.assertEqual(r['solutions'],[dict(key=[['xy','A']],segmentations=[['xy','xy']],plaintext_words=['AA'])])
    def test_unicode_literal(self):
        r=solve(['xy'],['\u00e9','e\u0301'],2)
        self.assertEqual(r['dictionary_types'],2)
        self.assertEqual(r['solution_count_found'],2)
    def test_unparsed(self):
        self.assertIsNone(parse('xy',{'x':'A'}))
    def test_invalid_map(self):
        with self.assertRaises(ValueError):extend(['z'],'C',{'x':'A','xy':'B'})
    def test_invalid_args(self):
        for args in [([],['A'],2),(['x','x'],['A'],2),(['x'],[''],2),(['x'],['A'],True)]:
            with self.assertRaises(ValueError):solve(*args)
    def test_empty_dictionary(self):
        self.assertTrue(solve(['x'],[],2)['no_match_only_if_complete'])
    def test_caps(self):
        for kwargs in [dict(solution_cap=1),dict(node_cap=1)]:
            r=solve(['x'],['A','B'],2,**kwargs)
            self.assertEqual(r['status'],'CENSORED');self.assertFalse(r['unique_only_if_complete']);self.assertFalse(r['no_match_only_if_complete'])
