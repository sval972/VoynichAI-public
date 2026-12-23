import copy,unittest
from fractions import Fraction
from src.corpus.spatial_components import threshold_mask,components,measure,translate_box,box_iou,evaluate

class SpatialComponentTests(unittest.TestCase):
    def test_empty_and_zero_width(self):
        for mask in [[],[[],[]],[[False]*4 for _ in range(3)]]:self.assertEqual(components(mask),[])
    def test_allink_geometry_and_pixel_centers(self):
        c=components([[True]*4 for _ in range(4)])[0]
        self.assertEqual((c['area'],c['bbox'],c['centroid']),(16,[0,0,4,4],[2,2]))
        self.assertEqual(c['pixel_indices'],list(range(16)))
    def test_diagonal_eight_connectivity(self):
        c=components([[True,False],[False,True]])
        self.assertEqual(len(c),1);self.assertEqual(c[0]['area'],2)
    def test_separated_points(self):
        self.assertEqual(len(components([[True,False,False],[False]*3,[False,False,True]])),2)
    def test_rational_centroid(self):
        c=components([[True,True],[True,False]])[0]
        self.assertEqual(c['centroid_twice_numerator'],[5,5]);self.assertEqual(c['centroid_denominator'],6)
    def test_threshold_equality_and_domain(self):
        self.assertEqual(threshold_mask([[0,127,128,255]],128),[[True,True,False,False]])
        for gray,t in [([[0,1],[0]],128),([[256]],128),([[-1]],128),([[True]],128),([[0]],-1),([[0]],257)]:
            with self.assertRaises(ValueError):threshold_mask(gray,t)
    def test_binary_contract(self):
        with self.assertRaises(ValueError):components([[1]])
        with self.assertRaises(ValueError):components([[True],[]])
    def test_body_ties_top_then_left(self):
        m=measure([[0,255,255,0]],128);self.assertEqual(m['body_id'],0)
        m=measure([[255,255,0],[255]*3,[0,255,255]],128);self.assertEqual(m['body_id'],0)
    def test_candidate_area_exact_one_fifth_and_height(self):
        gray=[[255]*12 for _ in range(20)]
        for y in range(20):gray[y][0]=0
        for y in (0,1):
            for x in (4,5):gray[y][x]=0
        m=measure(gray,128);self.assertEqual(m['candidate_ids'],[1]);self.assertTrue(m['body_height_ready'])
        gray[1][6]=0;self.assertEqual(measure(gray,128)['candidate_ids'],[])
    def test_small_speck_retained_but_not_candidate(self):
        gray=[[255]*10 for _ in range(20)]
        for y in range(20):gray[y][0]=0
        gray[0][4]=0;m=measure(gray,128)
        self.assertEqual(len(m['components']),2);self.assertEqual(m['candidate_ids'],[])
    def test_translation_and_iou(self):
        self.assertEqual(translate_box([0,0,2,3],[10,20]),[10,20,12,23])
        self.assertEqual(box_iou([0,0,2,2],[1,0,3,2]),Fraction(1,3))
        with self.assertRaises(ValueError):translate_box([0,0,0,2],[0,0])
    def test_input_immutability(self):
        gray=[[0,255],[255,0]];before=copy.deepcopy(gray);measure(gray,128);self.assertEqual(gray,before)
    def test_all_five_rows_required(self):
        with self.assertRaises(ValueError):evaluate([],[])
    def test_no_ink_has_no_body(self):
        m=measure([[255]*3 for _ in range(3)],128)
        self.assertIsNone(m['body_id']);self.assertFalse(m['body_height_ready']);self.assertEqual(m['components'],[])

if __name__=='__main__':unittest.main()
