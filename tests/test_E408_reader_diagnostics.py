import unittest,numpy as np
from tools.E408_reader_diagnostics import statistics,geometry
from src.imaging.ctc_numpy import loss_gradient
class Diagnosis(unittest.TestCase):
    def test_uniform(self):
        s=statistics(np.zeros((3,4)));self.assertEqual(s['blank_argmax_frames'],3);self.assertAlmostEqual(s['mean_blank_probability'],.25);self.assertAlmostEqual(s['mean_entropy_nats'],np.log(4))
    def test_shift(self):self.assertEqual(statistics(np.array([[1.,2.,3.]])),statistics(np.array([[101.,102.,103.]])))
    def test_malformed(self):
        with self.assertRaises(ValueError):statistics(np.array([[np.nan,0]]))
    def test_geometry(self):
        r=geometry(dict(row_index=1,source_size=[40,10],view_size=[5,32],target_labels=[1,1,2],status='CTC_INFEASIBLE'));self.assertEqual(r['minimum_CTC_frames'],4);self.assertFalse(r['old_feasible']);self.assertTrue(r['new_feasible'])
    def test_empty_gradient(self):
        a=np.array([[2.,1.,0.],[0.,1.,2.]]);loss,g=loss_gradient(a,[]);p=np.exp(a-a.max(1,keepdims=True));p/=p.sum(1,keepdims=True);p[:,0]-=1;self.assertLess(float(abs(g-p).max()),1e-12);self.assertGreater(loss,0)
