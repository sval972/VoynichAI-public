import unittest
from tools.E392_local_support import reachability,score_extrema

class SupportTests(unittest.TestCase):
    def test_disconnected(self):
        d=reachability(4,[(0,1,'q'),(2,4,'u')],['q','u'])
        self.assertEqual(d['reachable_nodes'],[0,1]);self.assertEqual(d['reverse_reachable_nodes'],[2,4]);self.assertEqual(d['reachable_dead_ends'],[1]);self.assertFalse(d['complete_target_state_reachable'])
    def test_null(self):
        self.assertTrue(reachability(3,[(0,1,None),(1,2,'q'),(2,3,None)],['q'])['complete_target_state_reachable'])
    def test_wrong_sequence(self):
        d=reachability(2,[(0,1,'u'),(1,2,'q')],['q','u']);self.assertEqual(d['greatest_reachable_column'],2);self.assertEqual(d['target_states'],[[0,0]])
    def test_repeat(self):
        d=reachability(2,[(0,1,'q'),(1,2,'q')],['q','q']);self.assertTrue(d['complete_target_state_reachable'])
    def test_parallel(self):
        d=reachability(1,[(0,1,'q'),(0,1,'u')],['u']);self.assertTrue(d['complete_target_state_reachable'])
    def test_empty(self):
        self.assertTrue(reachability(0,[],[])['complete_target_state_reachable']);self.assertEqual(reachability(2,[],[])['reachable_dead_ends'],[0])
    def test_invalid(self):
        with self.assertRaises(ValueError):reachability(2,[(1,0,'q')],['q'])
        with self.assertRaises(ValueError):reachability(1,[],[''])
    def test_extrema_ties_and_negative_margin(self):
        pats=[dict(id=i,scores={'q':[1,2],'u':[3,4]},decision={'accepted_label':None}) for i in [0,1]]
        d=score_extrema(pats,[[0,1,0],[1,3,1],[0,3,1]],['q','u'],['q'])['q']
        self.assertEqual(d['maximum_margin'],[-1,4]);self.assertEqual(d['maximizing_pattern_ids'],[0,1]);self.assertEqual(d['accepted_interval_count'],0);self.assertEqual(len(d['maximizing_intervals']),3)

if __name__=='__main__':unittest.main()
