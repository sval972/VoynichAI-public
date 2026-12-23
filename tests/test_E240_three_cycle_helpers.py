import unittest
from itertools import permutations
from fractions import Fraction as F
from tools.E240_three_cycle_helpers import moves,apply,partial,prunable,winner

class ThreeCycle(unittest.TestCase):
    def test_three_count(self):self.assertEqual(len(moves(3)),5)
    def test_four_count(self):self.assertEqual(len(moves(4)),14)
    def test_twenty_three_count(self):self.assertEqual(len(moves(23)),3795)
    def test_unique_moves(self):self.assertEqual(len({tuple(apply(list(range(4)),m)) for m in moves(4)}),14)
    def test_swaps_change_two(self):
        for m in moves(4):
            if m['kind']=='swap':self.assertEqual(sum(a!=b for a,b in zip(range(4),apply(list(range(4)),m))),2)
    def test_cycles_change_three(self):
        for m in moves(4):
            if m['kind']=='cycle':self.assertEqual(sum(a!=b for a,b in zip(range(4),apply(list(range(4)),m))),3)
    def test_all_bijective(self):
        for k in permutations(range(3)):
            for m in moves(3):self.assertEqual(sorted(apply(k,m)),[0,1,2])
    def test_rotations(self):self.assertEqual([apply([0,1,2],m) for m in moves(3)[3:]],[[1,2,0],[2,0,1]])
    def test_partial_completion_cover(self):
        k=[0,1,2,3];universe=[k]+[apply(k,m) for m in moves(4)]
        for m in moves(4):
            p=partial(k,m);self.assertEqual(sum(all(a is None or a==b for a,b in zip(p,q)) for q in universe),2 if m['kind']=='swap' else 6)
    def test_pruning_ties(self):self.assertTrue(prunable(F(2),F(2)));self.assertFalse(prunable(F(3),F(2)))
    def test_winner_key_tie(self):
        rows=[dict(full_score=[3,1],key=[1,0,2],move_index=0),dict(full_score=[3,1],key=[0,2,1],move_index=1),dict(full_score=None,key=[0,1,2],move_index=2)];self.assertEqual(winner(rows,F(2))['move_index'],1);self.assertIsNone(winner(rows,F(3)))
    def test_bad_literal_inputs(self):
        for K in (True,1,3.0):
            with self.assertRaises(ValueError):moves(K)
        with self.assertRaises(ValueError):apply([False,1,2],moves(3)[0])

if __name__=='__main__':unittest.main()
