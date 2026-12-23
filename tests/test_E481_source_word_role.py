import unittest
from tools.E481_source_word_role import role
class RoleTests(unittest.TestCase):
    def test_original(self):self.assertEqual(role(1,[1],[2]),'ORIGINAL_CRIB')
    def test_additional(self):self.assertEqual(role(2,[1],[2]),'ADDITIONAL_ANCHOR')
    def test_non_anchor(self):self.assertEqual(role(3,[1],[2]),'NON_ANCHOR')
    def test_overlap_and_bad_index(self):
        for args in [(1,[1],[1]),(True,[1],[2])]:
            with self.assertRaises(ValueError):role(*args)
if __name__=='__main__':unittest.main()
