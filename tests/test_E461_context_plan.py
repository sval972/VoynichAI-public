import unittest
from tools.E461_context_plan import context_plan
class ContextPlanTests(unittest.TestCase):
    def test_identity_margin(self):self.assertEqual(context_plan([40,50,80,90],[200,200],[200,200])['unclipped_working_box'],[1,11,119,129])
    def test_edges_have_no_halfpixel_offset(self):self.assertEqual(context_plan([2,4,8,10],[16,16],[8,8],0)['unclipped_working_box'],[1,2,4,5])
    def test_fractional_outward_rounding(self):self.assertEqual(context_plan(['7/3','10/3','23/3','29/3'],[20,20],[10,10],0)['unclipped_working_box'],[1,1,4,5])
    def test_clipping_is_refused(self):
        p=context_plan([1,2,9,10],[20,20],[20,20]);self.assertTrue(p['clipping_applied']);self.assertFalse(p['permitted'])
    def test_bad_inputs(self):
        for e in [[1.,2,3,4],[True,2,3,4],[1,2,1,4],[1,2,'NaN',4]]:
            with self.assertRaises(ValueError):context_plan(e,[20,20],[20,20])
if __name__=='__main__':unittest.main()
