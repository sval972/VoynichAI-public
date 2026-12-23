import unittest
from tools.E396_bounded_layered_rendering import decode
class BoundedTests(unittest.TestCase):
    def test_missing_point(self):
        d=decode([(0,0),(1,0)],{'a':[(0,0),(1,0),(1,1)]},[0],1);self.assertEqual(d['supported_sequence'],['a']);self.assertEqual(d['retained_route_costs'],[1])
    def test_extra_point(self):
        d=decode([(0,0),(1,0),(1,1)],{'a':[(0,0),(1,0)]},[0],1);self.assertEqual(d['supported_sequence'],['a']);self.assertEqual(d['retained_route_costs'],[1])
    def test_count_shared_extra_once(self):
        d=decode([(0,0),(1,0),(2,0)],{'a':[(0,0),(1,0),(1,1)],'b':[(0,0),(1,0),(0,1)]},[-1],1);self.assertIn(['a','b'],d['retained_sequences'])
    def test_no_best_score_selection(self):
        d=decode([(0,0),(1,0)],{'a':[(0,0),(1,0)],'b':[(0,0),(1,0),(1,1)]},[0],1);self.assertEqual(d['retained_route_costs'],[0,1]);self.assertEqual(d['reason'],'SEQUENCE_AMBIGUITY');self.assertIsNone(d['supported_sequence'])
    def test_zero_budget(self):
        self.assertEqual(decode([(0,0),(1,0)],{'a':[(0,0),(1,0),(1,1)]},[0],0)['reason'],'NO_RENDERING')
    def test_blank(self):
        self.assertEqual(decode([],{'a':[(0,0)]},[0],2)['reason'],'BLANK')
    def test_right_extent_limit(self):
        self.assertEqual(decode([(0,0)],{'a':[(0,0),(1,0)]},[0],1)['reason'],'NO_RENDERING')
    def test_state_censor(self):
        d=decode([(0,0),(1,0)],{'a':[(0,0),(1,0)]},[0],1,100,1);self.assertIsNone(d['exact_rendering_count']);self.assertEqual(d['reason'],'CENSORED')
    def test_route_censor(self):
        d=decode([(0,0)],{'a':[(0,0)],'b':[(0,0)]},[0],0,1);self.assertEqual(d['exact_rendering_count'],2);self.assertIsNone(d['supported_sequence'])
    def test_exact_cap(self):
        self.assertEqual(decode([(0,0)],{'a':[(0,0)]},[0],0,1,2)['status'],'COMPLETE')
    def test_unobserved_below_canvas(self):
        d=decode([(0,0)],{'a':[(0,0),(0,1)]},[0],1);self.assertEqual(d['canvas_height'],2);self.assertEqual(d['retained_route_costs'],[1])
    def test_invalid_budget(self):
        for b in [-1,True,1.2]:
            with self.assertRaises(ValueError):decode([(0,0)],{'a':[(0,0)]},[0],b)
    def test_extras_plus_missing(self):
        d=decode([(0,0),(1,1)],{'a':[(0,0),(1,0)]},[0],1);self.assertEqual(d['reason'],'NO_RENDERING');self.assertEqual(decode([(0,0),(1,1)],{'a':[(0,0),(1,0)]},[0],2)['retained_route_costs'],[2])
    def test_translate_origin(self):
        d=decode([(5,6)],{'a':[(9,10)]},[0],0);self.assertEqual(d['origin'],[5,6]);self.assertEqual(d['supported_sequence'],['a'])
    def test_missing_key_can_give_wrong_unique(self):
        true_a=[(0,0),(1,1)];d=decode(true_a,{'b':[(0,0),(1,0)]},[0],2)
        self.assertEqual(d['supported_sequence'],['b']);self.assertEqual(d['retained_route_costs'],[2])
if __name__=='__main__':unittest.main()
