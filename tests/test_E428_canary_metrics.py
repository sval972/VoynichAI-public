from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.E428_canary_metrics import score,aggregate,minimum
class Metrics(unittest.TestCase):
    def test_literal_vs_normalization(self):
        r=score('a\u0301','\u00e1');self.assertEqual(r['raw_errors'],2);self.assertEqual(r['NFD_errors'],0);self.assertFalse(r['raw_exact'])
    def test_unreadable(self):
        r=score('abc',None);self.assertEqual(r['raw_errors'],3);self.assertFalse(r['valid_empty']);self.assertTrue(r['unreadable'])
    def test_background_error(self):
        r=score('',None);self.assertFalse(r['raw_exact']);self.assertFalse(r['valid_empty'])
    def test_valid_empty(self):
        r=score('','');self.assertTrue(r['raw_exact']);self.assertTrue(r['valid_empty']);self.assertFalse(r['unreadable'])
    def test_weighted(self):
        r=aggregate([score('abcdefghij','abcdefghik'),score('x','y')]);self.assertEqual(r['raw_CER'],2/11)
    def test_timing(self):
        self.assertEqual(minimum([1,1,2,2]),6);self.assertEqual(minimum([]),0);self.assertEqual(minimum([1,2,1]),3)
if __name__=='__main__':unittest.main()
