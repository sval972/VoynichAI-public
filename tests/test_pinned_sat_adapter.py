from pathlib import Path
import unittest,hashlib,tempfile
from src.statistics.pinned_sat_adapter import normalize_model,status_of,verify_sha,solve_cnf,ROOT

class TestPinnedSatAdapter(unittest.TestCase):
    def test_true(self):self.assertEqual(status_of(True),'SAT')
    def test_false(self):self.assertEqual(status_of(False),'UNSAT_UNVERIFIED')
    def test_unknown(self):self.assertEqual(status_of(None),'UNKNOWN')
    def test_not_bool(self):
        with self.assertRaises(ValueError):status_of(1)
    def test_signed(self):self.assertEqual(normalize_model([-2,1],2),[True,False])
    def test_missing(self):
        with self.assertRaises(ValueError):normalize_model([1],2)
    def test_duplicate(self):
        with self.assertRaises(ValueError):normalize_model([1,-1],1)
    def test_range(self):
        with self.assertRaises(ValueError):normalize_model([0],1)
    def test_bool_literal(self):
        with self.assertRaises(ValueError):normalize_model([True],1)
    def test_zero_time(self):self.assertEqual(solve_cnf([[1]],1,seconds=0)['status'],'UNKNOWN')
    def test_hash_change(self):
        d=ROOT/'tmp/E747_fixtures';d.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=d) as folder:
            p=Path(folder)/'payload';p.write_bytes(b'a');h=hashlib.sha256(b'a').hexdigest();verify_sha(p,h);p.write_bytes(b'b')
            with self.assertRaises(ValueError):verify_sha(p,h)
    def test_valid_empty_model(self):self.assertEqual(normalize_model([],0),[])
