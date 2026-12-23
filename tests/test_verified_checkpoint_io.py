import unittest,tempfile,hashlib,zipfile
from pathlib import Path
import numpy as np
from src.imaging.verified_checkpoint_io import verified_npz
class CheckpointIOTests(unittest.TestCase):
 def test_exact_arrays_and_hash(self):
  with tempfile.TemporaryDirectory(dir='cache') as d:
   p=Path(d)/'model.npz';a={'W1':np.arange(100,dtype=float).reshape(10,10),'steps':np.array(12800)};r=verified_npz(p,a);self.assertEqual(r['sha256'],hashlib.sha256(p.read_bytes()).hexdigest());self.assertEqual(r['bytes'],p.stat().st_size)
   with np.load(p) as z:
    for k in a:np.testing.assert_array_equal(z[k],a[k])
   self.assertFalse(p.with_name(p.name+'.pending').exists())
 def test_existing_target_preserved(self):
  with tempfile.TemporaryDirectory(dir='cache') as d:
   p=Path(d)/'model.npz';p.write_bytes(b'old')
   with self.assertRaises(AssertionError):verified_npz(p,{'W1':np.ones(3)})
   self.assertEqual(p.read_bytes(),b'old')
 def test_pending_attempt_preserved(self):
  with tempfile.TemporaryDirectory(dir='cache') as d:
   p=Path(d)/'model.npz';q=p.with_name(p.name+'.pending');q.write_bytes(b'failed')
   with self.assertRaises(AssertionError):verified_npz(p,{'W1':np.ones(3)})
   self.assertEqual(q.read_bytes(),b'failed');self.assertFalse(p.exists())
 def test_key_validation(self):
  with tempfile.TemporaryDirectory(dir='cache') as d:
   for arrays in ({},{'../bad':np.ones(3)}):
    with self.assertRaises(ValueError):verified_npz(Path(d)/'model.npz',arrays)
if __name__=='__main__':unittest.main()
