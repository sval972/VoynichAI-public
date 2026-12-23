import unittest
from src.corpus.mixed_range_plan import mixed_ranges


class MixedRangeTests(unittest.TestCase):
    def test_empty(self):self.assertEqual(mixed_ranges([],7,3),[(0,2),(3,5),(6,6)])
    def test_preserve(self):self.assertEqual(mixed_ranges([dict(start=0,end=3)],9,2),[(0,3),(4,5),(6,7),(8,8)])
    def test_complete(self):self.assertEqual(mixed_ranges([dict(start=0,end=2)],3,1),[(0,2)])
    def test_invalid(self):
        for prefix in [[dict(start=1,end=2)],[dict(start=0,end=3),dict(start=3,end=4)],[dict(start=0,end=9)],[dict(start=0,end=-1)]]:
            with self.assertRaises(ValueError):mixed_ranges(prefix,9,2)
    def test_sizes(self):
        for total,size in [(0,2),(True,2),(3,0),(3,1.5)]:
            with self.assertRaises(ValueError):mixed_ranges([],total,size)
    def test_complete_small_domain(self):
        for total in range(1,25):
            for prefix_end in range(total+1):
                for chunk in range(1,8):
                    prefix=[] if prefix_end==0 else [dict(start=0,end=prefix_end-1)]
                    result=mixed_ranges(prefix,total,chunk)
                    self.assertEqual([i for a,b in result for i in range(a,b+1)],list(range(total)))


if __name__=='__main__':unittest.main()
