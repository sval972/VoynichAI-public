import unittest
from src.statistics.character_swap_control import plan,swap_literal

class Tests(unittest.TestCase):
    def test_involution(self):
        self.assertEqual(swap_literal(swap_literal('abba a',['a','b']),['a','b']),'abba a')
    def test_length(self):
        s='कख कं';t=swap_literal(s,['क','ख']);self.assertEqual(len(s),len(t));self.assertEqual([i for i,c in enumerate(s) if c==' '],[i for i,c in enumerate(t) if c==' '])
    def test_group_exclusion(self):
        a=[dict(segment_index=0,group_id='a',text='ab'),dict(segment_index=1,group_id='b',text='ab')];p=plan(a,64,1)
        self.assertEqual(p[0]['training_segment_ids'],[1]);self.assertEqual(p[0]['evaluation_segment_ids'],[0])
    def test_marks_excluded(self):
        a=[dict(segment_index=i,group_id=str(i),text='a b\u0301') for i in range(2)];self.assertEqual(plan(a,64,1)[0]['selected_pairs'][0]['pair'],['a','b'])
    def test_threshold(self):
        a=[dict(segment_index=i,group_id=str(i),text='ab') for i in range(2)];self.assertEqual(plan(a,64,2)[0]['selected_pairs'],[])
    def test_stable_limit(self):
        a=[dict(segment_index=i,group_id=str(i),text='abc') for i in range(2)];self.assertEqual(plan(a,1,1),plan(a,1,1));self.assertEqual(len(plan(a,1,1)[0]['eligible_pairs']),3);self.assertEqual(len(plan(a,1,1)[0]['selected_pairs']),1)
    def test_invalid(self):
        for pair in [['a','a'],['ab','c'],['a'],[1,'b']]:
            with self.assertRaises(ValueError):swap_literal('a',pair)
        with self.assertRaises(ValueError):plan([],True,1)

if __name__=='__main__':unittest.main()
