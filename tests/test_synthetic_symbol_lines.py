import unittest
import numpy as np
from src.imaging.synthetic_symbol_lines import render_symbols,synthetic_targets
from src.imaging.ctc_numpy import greedy_decode
class SyntheticSymbolTests(unittest.TestCase):
 def test_fixed_counts_disjoint(self):
  a,b=synthetic_targets();self.assertEqual(len(a),24);self.assertEqual(len(b),64);self.assertFalse(set(a)&set(b));self.assertEqual(sum(map(len,a)),52);self.assertEqual(sum(map(len,b)),192)
 def test_frame_answer(self):
  for target in ((2,),(2,2),(2,3,2),(5,5,5)):
   for mode in ('wide','variable'):
    r,x,frames=render_symbols(target,mode);log=np.full((len(frames),32),-10.);log[np.arange(len(frames)),frames]=10.;self.assertEqual(greedy_decode(log),list(target))
 def test_scalar_features(self):
  raster,X,frames=render_symbols((2,3,4,5));reading=raster[:,::-1];base=np.zeros((len(frames),8))
  for t in range(len(frames)):
   for b in range(8):base[t,b]=np.mean(1-reading[4*b:4*b+4,2*t:2*t+2].astype(float)/255)
  expected=np.zeros_like(X);expected[:,-1]=1
  for t in range(len(frames)):
   for j,offset in enumerate(range(-2,3)):
    if 0<=t+offset<len(frames):expected[t,8*j:8*j+8]=base[t+offset]
  self.assertTrue(np.array_equal(X,expected))
 def test_empty(self):
  r,x,f=render_symbols([]);self.assertEqual(f,[0,0]);self.assertTrue(np.all(x[:,:-1]==0))
 def test_repeated_symbol_separator(self):
  r,x,f=render_symbols((2,2),'variable');self.assertIn([2,0,2],[f[i:i+3] for i in range(len(f)-2)])
 def test_invalid(self):
  for target in ([1],[True],[6],[2]*9):
   with self.assertRaises(ValueError):render_symbols(target)
if __name__=='__main__':unittest.main()
