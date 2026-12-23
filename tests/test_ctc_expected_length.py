import unittest,torch
from src.imaging.ctc_expected_length import expected_collapsed_length as E,length_penalty as P,combined_objective as C
class LengthContracts(unittest.TestCase):
 def test_uniform_one(self):self.assertEqual(float(E(torch.zeros((1,2),dtype=torch.float64))),.5)
 def test_uniform_two(self):self.assertEqual(float(E(torch.zeros((2,2),dtype=torch.float64))),.75)
 def test_three_classes(self):self.assertAlmostEqual(float(E(torch.zeros((2,3),dtype=torch.float64))),10/9)
 def test_empty_target(self):self.assertEqual(float(P(torch.zeros((1,2),dtype=torch.float64),0)),.25)
 def test_known_length(self):self.assertEqual(float(P(torch.zeros((1,2),dtype=torch.float64),1)),.25)
 def test_nonfinite(self):
  with self.assertRaises(ValueError):E(torch.tensor([[float('nan'),0.]]))
 def test_infinite(self):
  with self.assertRaises(ValueError):E(torch.tensor([[float('inf'),0.]]))
 def test_empty(self):
  with self.assertRaises(ValueError):E(torch.zeros((0,2)))
 def test_class_bounds(self):
  with self.assertRaises(ValueError):E(torch.zeros((2,33)))
 def test_frame_bounds(self):
  with self.assertRaises(ValueError):E(torch.zeros((513,2)))
 def test_layout(self):
  with self.assertRaises(ValueError):E(torch.zeros((3,2)).T)
 def test_dtype(self):
  with self.assertRaises(ValueError):E(torch.zeros((2,2),dtype=torch.int64))
 def test_target_bounds(self):
  for n in (-1,True,3):
   with self.assertRaises(ValueError):P(torch.zeros((2,2)),n)
 def test_ctc_repeat_feasibility(self):
  with self.assertRaises(ValueError):C(torch.zeros((2,3)),[1,1])
 def test_zero_integration(self):
  for target in ([],[1],[1,1],[1,2]):
   z=torch.zeros((4,3),dtype=torch.float64,requires_grad=True);old=torch.nn.functional.ctc_loss(z.log_softmax(1)[:,None],torch.tensor(target,dtype=torch.long),torch.tensor([4]),torch.tensor([len(target)]),reduction='sum',zero_infinity=False)*(1/len(target) if target else 1);new=C(z,target,0);self.assertEqual(float(old),float(new));self.assertTrue(torch.equal(torch.autograd.grad(old,z,retain_graph=True)[0],torch.autograd.grad(new,z)[0]))
if __name__=='__main__':unittest.main()
