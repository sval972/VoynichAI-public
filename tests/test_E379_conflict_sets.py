import unittest
from tools.E379_conflict_sets import certificates
class Certificates(unittest.TestCase):
    def test_hall_triple(self):
        rows=[dict(mask=m,status='COMPLETE',count=0 if m==7 else 2) for m in range(1,8)]
        self.assertEqual(certificates(rows,7),dict(minimal_conflicts=[7],maximal_fits=[3,5,6],uncertain_certificates=[]))
    def test_single_missing_word(self):
        rows=[dict(mask=m,status='COMPLETE',count=0 if m&1 else 1) for m in range(1,4)]
        self.assertEqual(certificates(rows,3)['minimal_conflicts'],[1]);self.assertEqual(certificates(rows,3)['maximal_fits'],[2])
    def test_censored_blocks_certificate(self):
        rows=[dict(mask=1,status='CENSORED',count=0),dict(mask=2,status='COMPLETE',count=1),dict(mask=3,status='COMPLETE',count=0)]
        r=certificates(rows,3);self.assertEqual(r['minimal_conflicts'],[]);self.assertIn(dict(mask=3,kind='minimal_conflict'),r['uncertain_certificates'])
