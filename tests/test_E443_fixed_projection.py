import unittest
from fractions import Fraction as F
from tools.E443_fixed_projection import edge_matrix,project,context_plan
class ProjectionTests(unittest.TestCase):
    def test_identity(self):self.assertEqual(edge_matrix([[1,0,0],[0,1,0]]),[[F(1),F(0),F(0)],[F(0),F(1),F(0)]])
    def test_center_scaled_image_edges(self):
        m=edge_matrix([[2,0,F(1,2)],[0,3,1]]);self.assertEqual(project([[0,0],[4,5]],m),[(F(0),F(0)),(F(8),F(15))])
    def test_shear_and_translation(self):
        m=edge_matrix([[2,1,10],[-1,3,20]]);self.assertEqual(project([[4,5]],m),[(F(22),F(61,2))])
    def test_fractional_outward_crop(self):
        p=context_plan([1,2,5,6],[[F(3,2),0,F(1,4)],[0,F(5,4),F(1,8)]],[20,20]);self.assertEqual(p['unclipped_integer_box'],[1,2,8,8]);self.assertTrue(p['projected_context_contained'])
    def test_outside_is_explicit(self):
        p=context_plan([0,0,4,4],[[1,0,-2],[0,1,-3]],[8,8]);self.assertFalse(p['projected_context_contained']);self.assertTrue(p['clipping_applied']);self.assertEqual(p['clipped_integer_box'],[0,0,2,1])
    def test_reject_float_bool_or_bad_input(self):
        for m in [[[1.1,0,0],[0,1,0]],[[True,0,0],[0,1,0]],[[1,0],[0,1]],[[1,0,'NaN'],[0,1,0]]]:
            with self.assertRaises(ValueError):edge_matrix(m)
        with self.assertRaises(ValueError):context_plan([1,1,1,4],[[1,0,0],[0,1,0]],[8,8])
if __name__=='__main__':unittest.main()
