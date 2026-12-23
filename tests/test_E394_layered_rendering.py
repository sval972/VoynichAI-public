import unittest
from tools.E394_layered_rendering import decode
class RenderingTests(unittest.TestCase):
    def test_overlap(self):
        d=decode([(0,0),(1,0),(2,0)],{'a':[(0,0),(1,0)]},[-1,0])
        self.assertEqual(d['supported_sequence'],['a','a']);self.assertEqual(d['exact_rendering_count'],1)
    def test_alias(self):
        d=decode([(0,0),(1,0)],{'a':[(0,0),(1,0)],'b':[(0,0),(1,0)]},[0]);self.assertEqual(d['reason'],'SEQUENCE_AMBIGUITY');self.assertEqual(d['exact_rendering_count'],2)
    def test_blank(self):
        self.assertEqual(decode([],{'a':[(0,0)]},[0])['reason'],'BLANK')
    def test_no_ink_deletion(self):
        self.assertEqual(decode([(0,0),(0,1)],{'a':[(0,0)]},[0])['reason'],'NO_RENDERING')
    def test_gap(self):
        self.assertEqual(decode([(0,0),(2,0)],{'a':[(0,0)]},[0,1])['supported_sequence'],['a','a'])
    def test_extra_template_ink(self):
        self.assertEqual(decode([(0,0)],{'a':[(0,0),(1,0)]},[0])['reason'],'NO_RENDERING')
    def test_capped_routes(self):
        d=decode([(0,0)],{'a':[(0,0)],'b':[(0,0)]},[0],1);self.assertEqual(d['reason'],'CENSORED');self.assertIsNone(d['supported_sequence']);self.assertEqual(d['exact_rendering_count'],2)
    def test_capped_states(self):
        d=decode([(0,0)],{'a':[(0,0)]},[0],100,1);self.assertEqual(d['status'],'CENSORED');self.assertIsNone(d['exact_rendering_count']);self.assertEqual(d['proven_rendering_count_lower_bound'],0)
    def test_exact_state_cap(self):
        d=decode([(0,0)],{'a':[(0,0)]},[0],100,2);self.assertEqual(d['status'],'COMPLETE');self.assertEqual(d['exact_rendering_count'],1)
    def test_extensive_ambiguity(self):
        d=decode([(x,0) for x in range(100)],{'a':[(0,0)],'b':[(0,0)]},[0],3);self.assertEqual(d['exact_rendering_count'],2**100);self.assertEqual(len(d['retained_routes']),3);self.assertEqual(d['status'],'CENSORED')
    def test_origin(self):
        d=decode([(10,20)],{'a':[(2,3)]},[0]);self.assertEqual(d['origin'],[10,20]);self.assertEqual(d['supported_sequence'],['a'])
    def test_advancing_requirement(self):
        with self.assertRaises(ValueError):decode([(0,0)],{'a':[(0,0)]},[-1])
    def test_bad_inputs(self):
        for pts,key,g in [([(0,0),(0,0)],{'a':[(0,0)]},[0]), ([(0,0)],{},[0]), ([(0,0)],{'a':[(0,0)]},[False]), ([(0,0)],{'a':[]},[0])]:
            with self.assertRaises(ValueError):decode(pts,key,g)
    def test_spelling_and_count_separate(self):
        d=decode([(0,0),(1,0),(2,0),(3,0)],{'a':[(0,0),(1,0)]},[-1,0]);self.assertIsNone(d['supported_sequence']);self.assertEqual(d['retained_sequences'],[['a','a'],['a','a','a']])
if __name__=='__main__':unittest.main()
