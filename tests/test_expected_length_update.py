import unittest,torch
from tools.E208_length_integration_helpers import cases
from src.imaging.ctc_expected_length import combined_objective as C
from src.imaging.expected_length_replay import replay_length_update
class IntegrationContracts(unittest.TestCase):
 def test_cases(self):self.assertEqual(len(cases()),8)
 def test_feasibility(self):self.assertTrue(all(z['T']>=len(z['target'])+sum(a==b for a,b in zip(z['target'],z['target'][1:])) for z in cases()))
 def test_same_input_empty_real(self):self.assertTrue(all(cases()[i]['input']==cases()[i+1]['input'] for i in range(0,8,2)))
 def test_weights(self):
  for w in (-.1,1.1,float('nan')):
   with self.assertRaises(ValueError):C(torch.zeros((4,32)),[],w)
 def test_label_bounds(self):
  for y in ([0],[32],[True]):
   with self.assertRaises(ValueError):C(torch.zeros((4,32)),y)
 def test_empty_scaling(self):self.assertAlmostEqual(float(C(torch.zeros((4,32)),[],0)),4*__import__('math').log(32))
 def test_penalty_positive(self):self.assertGreater(float(C(torch.zeros((4,32)),[],.25)),float(C(torch.zeros((4,32)),[],0)))
 def test_count_does_not_replace_identity(self):
  z=torch.zeros((3,32),dtype=torch.float64);z[0,1]=10;z[1,2]=10;z[2,1]=10;a=[1,2,1];b=[2,1,2];self.assertLess(float(C(z,a,.25)),float(C(z,b,.25)));self.assertAlmostEqual(float(C(z,a,.25)-C(z,a,0)),float(C(z,b,.25)-C(z,b,0)))
if __name__=='__main__':unittest.main()

