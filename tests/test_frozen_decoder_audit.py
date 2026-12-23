import unittest,math
import numpy as np
from src.imaging.frozen_decoder_audit import audit_logits
class FrozenDecoderTests(unittest.TestCase):
 def test_probability_contrast(self):
  r=audit_logits(np.log([[.6,.4],[.6,.4]]),[1],8);self.assertEqual(r['result']['labels'],[1]);self.assertEqual(r['greedy_labels'],[]);self.assertAlmostEqual(r['selected_minus_greedy_log_probability'],math.log(.64/.36));self.assertEqual(r['edit_errors'],0);self.assertEqual(r['greedy_edit_errors'],1)
 def test_target_does_not_guide_search(self):
  a=np.array([[.2,.4,-.1],[.6,-.3,.2],[.1,-.2,.7]]);r=audit_logits(a,[1],8);s=audit_logits(a,[2],8);self.assertEqual(r['result'],s['result']);self.assertEqual(r['exact_selected_log_probability'],s['exact_selected_log_probability'])
 def test_pruning_probability_bound(self):r=audit_logits(np.zeros((4,3)),[1,2],1);self.assertLessEqual(r['result']['stored_log_probability'],r['exact_selected_log_probability']+1e-10)
 def test_empty_selected_valid(self):r=audit_logits(np.array([[100.,-100],[100,-100]]),[1],1);self.assertEqual(r['result']['labels'],[]);self.assertTrue(math.isfinite(r['exact_selected_log_probability']))
 def test_repeated_target(self):r=audit_logits(np.array([[-10.,10],[10,-10],[-10,10]]),[1,1],8);self.assertEqual(r['edit_errors'],0)
 def test_error_count_not_posterior_claim(self):r=audit_logits(np.log([[.6,.4],[.6,.4]]),[],8);self.assertTrue(r['selected_minus_greedy_log_probability']>0);self.assertEqual(r['edit_errors'],1)
if __name__=='__main__':unittest.main()
