import unittest
from fractions import Fraction as F
from src.statistics.latent_expansion_counts import ExpansionCounter as C

class ExpansionCountTests(unittest.TestCase):
    def test_two_length_paths(self):
        s=C(['x','xy'],2,[0]*4).statistics('xx','aaa')
        self.assertAlmostEqual(s['probability'],float(F(8,75)))
        self.assertAlmostEqual(s['spelling_counts']['x','a'],1);self.assertAlmostEqual(s['spelling_counts']['x','aa'],1)
    def test_literal_marker_collision(self):
        s=C(['a'],2,[0,0]).statistics('a','a');self.assertEqual(s['probability'],1);self.assertEqual(s['spelling_counts'],{('a','a'):.5})
    def test_compound_overlap(self):
        s=C(['x','xx'],2,[0]*4).statistics('xx','aa');self.assertAlmostEqual(s['probability'],float(F(4,15)))
        self.assertAlmostEqual(s['spelling_counts']['x','a'],.5);self.assertAlmostEqual(s['spelling_counts']['xx','aa'],.75)
    def test_actual_spelling_preserved(self):self.assertEqual(C(['x'],2,[0,0]).statistics('x','ab')['spelling_counts'],{('x','ab'):1.})
    def test_empty_original(self):self.assertEqual(C(['x'],2,[0,0]).statistics('',''),dict(probability=1.,spelling_counts={}))
    def test_unsupported(self):self.assertEqual(C(['x'],2,[0,0]).statistics('z','a'),dict(probability=0.,spelling_counts={}))
    def test_literal_only_no_mark_count(self):self.assertEqual(C(['x'],2,[0,0]).statistics('ab','ab')['spelling_counts'],{})
    def test_unicode_spelling(self):self.assertEqual(C(['x'],2,[0,0]).statistics('x','üa')['spelling_counts'],{('x','üa'):1.})
    def test_invalid_dimension(self):
        with self.assertRaises(ValueError):C(['x'],2,[0])
    def test_invalid_weight(self):
        with self.assertRaises(ValueError):C(['x'],2,[float('nan'),0])
    def test_invalid_string(self):
        with self.assertRaises(ValueError):C(['x'],2,[0,0]).statistics(1,'a')
    def test_underflow_is_not_zero_support(self):
        with self.assertRaises(FloatingPointError):C(['x'],1,[40]).statistics('a'*30,'a'*30)

if __name__=='__main__':unittest.main()
