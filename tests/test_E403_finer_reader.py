import unittest,torch
from tools.E402_reader import Reader,minimum_steps
from tools.E403_finer_reader import FinerReader
class Tests(unittest.TestCase):
    def test_lengths_and_parameter_count(self):
        torch.set_num_threads(1);m=FinerReader(4);old=Reader(4);self.assertEqual(sum(p.numel() for p in m.parameters()),sum(p.numel() for p in old.parameters()))
        for w in [2,17,28,41]:self.assertEqual(tuple(m(torch.zeros(1,1,32,w)).shape),(w,1,4))
    def test_repeat_feasibility(self):self.assertEqual(minimum_steps([1,1,2]),4);self.assertLessEqual(minimum_steps([1,1,2]),17)
if __name__=='__main__':unittest.main()
