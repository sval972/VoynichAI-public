import unittest,copy
from tools.E359_horizontal_candidates import candidates
def c(p,w):
    xs=[x%w for x in p];ys=[x//w for x in p]
    return dict(area=len(p),pixels=p,bbox=[min(xs),min(ys),max(xs)+1,max(ys)+1])
class Projection(unittest.TestCase):
    def test_separated(self):self.assertEqual(candidates([c([0],5),c([3],5)],5,1,1)['candidate_count'],2)
    def test_contiguous(self):self.assertEqual(candidates([c([0],5),c([1],5)],5,1,1)['candidate_count'],1)
    def test_vertical_overlap(self):self.assertEqual(candidates([c([0,1],5),c([5,6],5)],5,2,1)['units'][0]['component_indices'],[0,1])
    def test_small_retained(self):
        r=candidates([c([0,1],5),c([3],5)],5,1,2);self.assertEqual(r['excluded_small_component_indices'],[1]);self.assertEqual(r['candidate_count'],1)
    def test_empty(self):self.assertEqual(candidates([],5,2,1)['units'],[])
    def test_disconnected_projection(self):
        with self.assertRaises(ValueError):candidates([c([0,2],5)],5,1,1)
    def test_bad_bbox(self):
        v=c([0],5);v['bbox']=[0,0,2,1]
        with self.assertRaises(ValueError):candidates([v],5,1,1)
    def test_no_mutation(self):
        v=[c([0,1],5),c([3],5)];old=copy.deepcopy(v);candidates(v,5,1,1);self.assertEqual(v,old)
