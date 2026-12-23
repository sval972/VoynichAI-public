import unittest,torch
from pathlib import Path
class PrecisionGraph(unittest.TestCase):
 def test_split_cast_loss_same_gradient_different(self):
  x=torch.tensor(1.,dtype=torch.float32,requires_grad=True);a=x.double()*100000001+x.double()*-100000000;g1=float(torch.autograd.grad(a,x)[0]);d=x.double();b=d*100000001+d*-100000000;g2=float(torch.autograd.grad(b,x)[0]);self.assertEqual(float(a),float(b));self.assertEqual(g1,0);self.assertEqual(g2,1)
 def test_zero_branch_identity(self):
  x=torch.tensor(1.,dtype=torch.float32,requires_grad=True);a=x.double()*3;self.assertEqual(float(torch.autograd.grad(a,x)[0]),3.)
 def test_original_failure_retained(self):
  import json
  z=json.loads(Path('results/E208/v1/replay_failure_v1.json').read_text(encoding='utf8'));self.assertEqual(z['status'],'fail');self.assertEqual(z['loss_difference'],0.);self.assertNotEqual(z['norm_difference'],0.)
if __name__=='__main__':unittest.main()
