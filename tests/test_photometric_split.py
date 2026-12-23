import unittest,copy
from src.corpus.photometric_split import select_threshold,transform

class PhotometricSplitTests(unittest.TestCase):
    def test_empty_abstains(self):self.assertIsNone(select_threshold([])['threshold'])
    def test_constant_abstains(self):self.assertEqual(select_threshold([[160]*3]*2)['reason'],'NOT_READY_NO_CONTRAST')
    def test_two_levels_lowest_gap_threshold(self):self.assertEqual(select_threshold([[0,255]])['threshold'],1)
    def test_shifted_two_levels(self):self.assertEqual(select_threshold([[10,20]])['threshold'],11)
    def test_equal_objective_tie(self):self.assertEqual(select_threshold([[0,1,2]])['threshold'],1)
    def test_exact_score_and_input_unchanged(self):
        g=[[0,255],[255,0]];before=copy.deepcopy(g);r=select_threshold(g)
        self.assertEqual(g,before);self.assertEqual(r['exact_score'],[260100,1])
    def test_ragged_rejected(self):
        with self.assertRaises(ValueError):select_threshold([[0],[0,1]])
    def test_invalid_sample_rejected(self):
        for v in [True,-1,256,1.0]:
            with self.assertRaises(ValueError):select_threshold([[v]])
    def test_photometric_formulae(self):
        g=[[0,255],[4,128]]
        want={'I0':g,'I1':[[32,159],[34,96]],'I2':[[160,223],[161,192]],'I3':[[120,247],[122,184]],'I4':[[32,159],[98,160]],'C0':[[160,160],[160,160]]}
        for k,v in want.items():self.assertEqual(transform(g,k),v)
    def test_gradient_requires_height(self):
        with self.assertRaises(ValueError):transform([[0,255]],'I4')
    def test_neighbor_canvas_preserves_source(self):
        g=[[50,100] for _ in range(22)];a=transform(g,'C1')
        self.assertEqual((len(a[0]),len(a)),(24,22))
        for y in range(22):
            self.assertEqual(a[y][:2],g[y]);self.assertEqual(a[y][2:12],[255]*10)
            self.assertEqual(a[y][12:14],[0,0] if 10<=y<12 else [255,255])
    def test_unknown_condition_rejected(self):
        with self.assertRaises(ValueError):transform([[0]],'OTHER')
