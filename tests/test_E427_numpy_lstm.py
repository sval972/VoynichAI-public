from pathlib import Path
import sys,unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.E427_numpy_lstm import direction,bidi
def zeros():return [np.zeros((4,1)),np.zeros((4,1)),np.zeros(4),np.zeros(4)]
class LSTM(unittest.TestCase):
    def test_zero(self):self.assertTrue(np.array_equal(direction(np.ones((5,1)),*zeros()),np.zeros((5,1))))
    def test_one_cell(self):
        wi,wh,bi,bh=zeros();wi[2,0]=1;r=direction(np.array([[.3]]),wi,wh,bi,bh);self.assertAlmostEqual(r[0,0],.5*np.tanh(.5*np.tanh(.3)),places=15)
    def test_recurrence(self):
        wi,wh,bi,bh=zeros();bi[2]=.4;r=direction(np.zeros((3,1)),wi,wh,bi,bh);expected=[.5*np.tanh((1-.5**n)*np.tanh(.4)) for n in [1,2,3]];np.testing.assert_allclose(r[:,0],expected,rtol=0,atol=1e-15)
    def test_reverse(self):
        wi,wh,bi,bh=zeros();wi[2,0]=1;x=np.array([[.1],[.3],[.6]]);np.testing.assert_array_equal(direction(x,wi,wh,bi,bh,reverse=True),direction(x[::-1],wi,wh,bi,bh)[::-1])
    def test_empty(self):self.assertEqual(direction(np.zeros((0,1)),*zeros()).shape,(0,1))
    def test_bad(self):
        for x in [np.array([1]),np.array([[np.nan]]),np.zeros((3,2))]:
            with self.assertRaises(ValueError):direction(x,*zeros())
if __name__=='__main__':unittest.main()
