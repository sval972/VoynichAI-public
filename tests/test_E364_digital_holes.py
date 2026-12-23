import unittest,copy
from tools.E364_digital_holes import holes
class HoleTopology(unittest.TestCase):
    def test_empty(self):self.assertEqual(holes(b'',0,0),[])
    def test_solid(self):self.assertEqual(holes(bytes([1]*9),3,3),[])
    def test_small_ring(self):self.assertEqual(holes(bytes([1,1,1,1,0,1,1,1,1]),3,3),[dict(area=1,bbox=[1,1,2,2],pixels=[4])])
    def test_large_ring(self):
        m=bytes(1 if x in (0,4) or y in (0,4) else 0 for y in range(5) for x in range(5));self.assertEqual(holes(m,5,5)[0]['area'],9)
    def test_two_holes(self):self.assertEqual(len(holes(bytes([1,1,1,1,1,1,0,1,0,1,1,1,1,1,1]),5,3)),2)
    def test_diagonal_escape(self):
        m=bytes([0,1,1,1,0,1,1,1,1]);self.assertEqual(len(holes(m,3,3,8)),1);self.assertEqual(len(holes(m,3,3,4)),0)
    def test_open_ring(self):self.assertEqual(holes(bytes([1,0,1,1,0,1,1,1,1]),3,3),[])
    def test_invalid(self):
        for m,w,h in ((b'\x02',1,1),(b'\x01',2,1),(b'',-1,0)):
            with self.assertRaises(ValueError):holes(m,w,h)
    def test_padded_cap(self):
        with self.assertRaises(RuntimeError):holes(bytes([0]*9),3,3,8,24)
    def test_nonmutation(self):
        m=bytearray([1,1,1,1,0,1,1,1,1]);old=copy.deepcopy(m);holes(m,3,3);self.assertEqual(m,old)
