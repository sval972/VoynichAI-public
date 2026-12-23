import unittest,tempfile,hashlib,os
from pathlib import Path
from unittest.mock import patch
import numpy as np
from src.imaging.native_checkpoint_io import native_verified_npz,native_write_new
@unittest.skipUnless(os.name=='nt','Windows-only execution adapter')
class NativeCheckpointTests(unittest.TestCase):
 def test_native_flush_exact_archive(self):
  with tempfile.TemporaryDirectory(dir='cache') as d:
   p=Path(d)/'model.npz';arrays=dict(W1=np.arange(150,dtype=float).reshape(10,15),steps=np.array(8960));r=native_verified_npz(p,arrays);self.assertTrue(r['native_flush_completed']);self.assertTrue(r['write_through_flag']);self.assertEqual(r['sha256'],hashlib.sha256(p.read_bytes()).hexdigest())
   with np.load(p,allow_pickle=False) as a:
    for k in arrays:np.testing.assert_array_equal(a[k],arrays[k])
   self.assertFalse(p.with_name(p.name+'.pending').exists())
 def test_existing_native_file_preserved(self):
  with tempfile.TemporaryDirectory(dir='cache') as d:
   p=Path(d)/'existing.bin';p.write_bytes(b'old')
   with self.assertRaises(OSError):native_write_new(p,b'new')
   self.assertEqual(p.read_bytes(),b'old')
 def test_target_and_pending_preserved(self):
  with tempfile.TemporaryDirectory(dir='cache') as d:
   p=Path(d)/'model.npz';q=p.with_name(p.name+'.pending');q.write_bytes(b'failure')
   with self.assertRaises(AssertionError):native_verified_npz(p,dict(W1=np.ones(3)))
   self.assertEqual(q.read_bytes(),b'failure');self.assertFalse(p.exists())
 def test_unicode_path(self):
  with tempfile.TemporaryDirectory(dir='cache') as d:
   p=Path(d)/'checkpoint_א.npz';native_verified_npz(p,dict(W1=np.ones(3)));self.assertTrue(p.exists())
 def test_does_not_call_CRT_fsync(self):
  with tempfile.TemporaryDirectory(dir='cache') as d:
   with patch('os.fsync',side_effect=OSError(9,'bad descriptor')):native_verified_npz(Path(d)/'model.npz',dict(W1=np.ones(3)))
 def test_key_and_bytes_rejections(self):
  with tempfile.TemporaryDirectory(dir='cache') as d:
   for arrays in ({},{'../bad':np.ones(3)}):
    with self.assertRaises(ValueError):native_verified_npz(Path(d)/'model.npz',arrays)
   for data in ('notbytes',b''):
    with self.assertRaises(ValueError):native_write_new(Path(d)/'file.bin',data)
if __name__=='__main__':unittest.main()
