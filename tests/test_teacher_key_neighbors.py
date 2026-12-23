import unittest,copy
from src.statistics.teacher_key_neighbors import one_move_neighbors
class Tests(unittest.TestCase):
    def test_one_singleton(self):self.assertEqual(one_move_neighbors([0],1),[])
    def test_unused_letters(self):self.assertEqual(one_move_neighbors([0],3),[(1,),(2,)])
    def test_swap(self):self.assertEqual(one_move_neighbors([0,1],2),[(1,0)])
    def test_count(self):self.assertEqual(len(one_move_neighbors([0,1],4)),5)
    def test_no_teacher(self):self.assertNotIn((0,1),one_move_neighbors([0,1],4))
    def test_no_padding(self):self.assertTrue(all(len(k)==2 for k in one_move_neighbors([0,1],4)))
    def test_injective(self):self.assertTrue(all(len(set(k))==2 for k in one_move_neighbors([0,1],4)))
    def test_empty_rejected(self):
        with self.assertRaises(ValueError):one_move_neighbors([],4)
    def test_duplicates_rejected(self):
        with self.assertRaises(ValueError):one_move_neighbors([0,0],4)
    def test_outside_rejected(self):
        with self.assertRaises(ValueError):one_move_neighbors([4],4)
    def test_bool_rejected(self):
        with self.assertRaises(ValueError):one_move_neighbors([True],4)
    def test_immutable(self):
        key=[0,1];old=copy.deepcopy(key);one_move_neighbors(key,4);self.assertEqual(key,old)
if __name__=='__main__':unittest.main()
