import unittest
from tools.E257_common_start_helpers import starts
class CommonStartTests(unittest.TestCase):
    def test_permutation(self):self.assertTrue(all(sorted(k)==list(range(23)) for k in starts(23,32,'E257-common-random-starts-v1')))
    def test_reproducible(self):self.assertEqual(starts(23,32,'fixed'),starts(23,32,'fixed'))
    def test_prefix(self):self.assertEqual(starts(23,5,'fixed'),starts(23,32,'fixed')[:5])
    def test_duplicates_retained(self):self.assertEqual(len(starts(2,10,'fixed')),10);self.assertLessEqual(len({tuple(k) for k in starts(2,10,'fixed')}),2)
    def test_invalid(self):
        for args in ((True,1,'x'),(1,1,'x'),(23,0,'x'),(23,1,''),(23,True,'x')):
            with self.assertRaises(ValueError):starts(*args)
if __name__=='__main__':unittest.main()
