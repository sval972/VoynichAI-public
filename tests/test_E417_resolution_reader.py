import unittest,numpy as np,torch
from tools.E417_resolution_geometry import geometry,pixels64
from tools.E402_reader import Reader,minimum_steps
from tools.E403_finer_reader import FinerReader
from tools.E404_cpu64_loss import ctc64
class Resolution(unittest.TestCase):
    def test_lengths(self):
        torch.set_num_threads(1);model=Reader(4)
        for w in [2,34,57,83]:self.assertEqual(tuple(model(torch.zeros(1,1,64,w)).shape),(w//2,1,4))
    def test_parameters(self):self.assertEqual(sum(p.numel() for p in Reader(4).parameters()),sum(p.numel() for p in FinerReader(4).parameters()))
    def test_repeats(self):self.assertEqual(minimum_steps([1,1,2]),4)
    def test_geometry(self):self.assertEqual(geometry(4814,173)['view_size'],[1781,64]);self.assertEqual(geometry(99999,1)['view_size'],[2048,64]);self.assertEqual(geometry(1,99999)['view_size'],[2,64])
    def test_invalid(self):
        for pair in [(0,1),(1,-1),(True,1),(1.,1)]:
            with self.assertRaises(ValueError):geometry(*pair)
    def test_pixels(self):
        a=np.full((64,2),255,dtype=np.uint8);self.assertTrue(np.array_equal(pixels64(a),np.zeros((1,1,64,2),np.float32)))
        with self.assertRaises(ValueError):pixels64(a[:32])
    def test_empty(self):
        logits=torch.tensor([[[1.,2.,3.]],[[4.,1.,0.]]],dtype=torch.float64,requires_grad=True);cost=ctc64(logits,[]);expected=-logits.log_softmax(2)[:,0,0].sum();self.assertLess(abs(float(cost.detach())-float(expected.detach())),1e-12)
