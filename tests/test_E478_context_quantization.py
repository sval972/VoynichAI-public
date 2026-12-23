import unittest
import numpy as np
from tools.E478_context_quantization import quantize
class QuantizationTests(unittest.TestCase):
    def test_ties_positive(self):
        np.testing.assert_array_equal(quantize(np.array([[[.5,1.5,254.5]]],dtype=np.float64)),[[[1,2,255]]])
    def test_endpoints(self):
        np.testing.assert_array_equal(quantize(np.array([[[0.,255.,128.]]],dtype=np.float64)),[[[0,255,128]]])
    def test_no_clipping(self):
        with self.assertRaises(ValueError):quantize(np.array([[[-.01,0.,255.]]],dtype=np.float64))
    def test_dtype_and_nonfinite(self):
        for a in [np.zeros((1,1,3),dtype=np.float32),np.array([[[np.nan,1,1]]])]:
            with self.assertRaises(ValueError):quantize(a)
if __name__=='__main__':unittest.main()
