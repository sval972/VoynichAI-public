import unittest,numpy as np,torch
from tools.E405_controlled_learning import rotation_donors,pixels,median_constant
from tools.E403_finer_reader import FinerReader
from tools.E404_cpu64_loss import ctc64
from src.imaging.ctc_numpy import loss_gradient
class Tests(unittest.TestCase):
    def test_complete_rotation(self):self.assertEqual(rotation_donors([[1,1],[2],[1,2]],[10,10,10]),dict(offset=1,donors=[1,2,0]))
    def test_infeasible_closed(self):self.assertIsNone(rotation_donors([[1]*6,[2]*9],[11,17]))
    def test_identical_targets_closed(self):self.assertIsNone(rotation_donors([[1],[1]],[5,5]))
    def test_pixel_endpoints(self):
        a=np.tile(np.array([0,255],dtype=np.uint8),(32,1));p=pixels(a);self.assertEqual(tuple(p.shape),(1,1,32,2));self.assertTrue(np.all(p[:,:,:,0]==1));self.assertTrue(np.all(p[:,:,:,1]==0));self.assertEqual(median_constant(a),0.5)
    def test_identical_initialization(self):
        a=FinerReader(4);b=FinerReader(4);b.load_state_dict(a.state_dict());self.assertTrue(all(torch.equal(v,b.state_dict()[k]) for k,v in a.state_dict().items()))
    def test_weighted_empty_gradient(self):
        a=np.random.default_rng(405001).normal(size=(7,4));x=torch.tensor(a,dtype=torch.float64,requires_grad=True);loss=ctc64(x[:,None,:],[])*4/7;loss.backward();ref,g=loss_gradient(a,[]);self.assertAlmostEqual(float(loss.detach()),ref*4/7,places=10);self.assertLess(float(np.max(np.abs(x.grad.numpy()-g*4/7))),1e-10)
if __name__=='__main__':unittest.main()
