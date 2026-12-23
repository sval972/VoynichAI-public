import unittest
from src.corpus.context_overlap import index_windows,shared_windows

class Tests(unittest.TestCase):
    def test_boundaries(self):
        self.assertEqual(index_windows([(0,['a']),(1,['b'])],2),{})
    def test_repetition(self):
        self.assertEqual(index_windows([(0,['a','a','a'])],2),{('a','a'):[[0,0],[0,1]]})
    def test_literal(self):
        self.assertEqual(shared_windows([(0,['A','á'])],[(1,['a','a\u0301'])],1),[])
    def test_matching(self):
        self.assertEqual(shared_windows([(0,['a','b'])],[(1,['x','a','b'])],2),[dict(words=['a','b'],left=[[0,0]],right=[[1,1]])])
    def test_invalid(self):
        for width in [0,-1,True,1.5]:
            with self.assertRaises(ValueError):index_windows([],width)
        with self.assertRaises(ValueError):index_windows([(0,[''])],1)
    def test_short(self):
        self.assertEqual(shared_windows([(0,['a'])],[(1,['a'])],3),[])

if __name__=='__main__':unittest.main()
