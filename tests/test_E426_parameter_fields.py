import sys,unittest
from pathlib import Path
from types import SimpleNamespace as S
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.E426_parameter_fields import fields_flat,lstm_fields,assert_exact,GATES
class Fields(unittest.TestCase):
    def test_shape(self):self.assertTrue(np.array_equal(fields_flat([1,2,3,4],(2,2)),np.array([[1,2],[3,4]],dtype=np.float32)))
    def test_bad_size(self):
        with self.assertRaises(ValueError):fields_flat([1],(2,))
    def test_nonfinite(self):
        with self.assertRaises(ValueError):fields_flat([float('nan')],(1,))
    def test_gate_order(self):
        p=S(**{g+s:S(floatValue=[i+1]) for i,g in enumerate(GATES) for s in ['WeightMatrix','RecursionMatrix','BiasVector']});r=lstm_fields(p,(4,1),(4,1),(4,));self.assertEqual(r['weight_ih'].ravel().tolist(),[1,2,3,4]);self.assertEqual(r['bias_ih'].tolist(),[0]*4)
    def test_exact(self):self.assertTrue(assert_exact(np.array([1],dtype=np.float32),np.array([1],dtype=np.float32)))
    def test_refusal(self):
        for a in [np.array([1],dtype=np.float64),np.array([2],dtype=np.float32),np.array([[1]],dtype=np.float32)]:
            with self.assertRaises(ValueError):assert_exact(a,np.array([1],dtype=np.float32))
if __name__=='__main__':unittest.main()
