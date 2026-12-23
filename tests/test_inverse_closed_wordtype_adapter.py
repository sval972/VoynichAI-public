import unittest
from src.statistics.inverse_closed_wordtype_adapter import infer_wordtype_image
class Cases(unittest.TestCase):
    def test_membership_does_not_imply_full_type_image(self):
        r=infer_wordtype_image([[0]],['0','1'],closed_plain_wordtypes=True,max_expansion=1);self.assertEqual(r['status'],'COMPLETE');self.assertEqual(len(r['backend_result']['solutions']),2);self.assertEqual(r['exact_wordtype_image_keys'],[]);self.assertEqual(len(r['keys_rejected_only_for_incomplete_observed_type_coverage']),2)
    def test_closed_assumption_required(self):
        with self.assertRaises(ValueError):infer_wordtype_image([[0]],['0'],closed_plain_wordtypes=False)
if __name__=='__main__':unittest.main()
