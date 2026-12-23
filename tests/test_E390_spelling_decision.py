import unittest
from tools.E386_sequence_graph import solve
from tools.E390_spelling_decision import decide_spelling
class SpellingFixtures(unittest.TestCase):
    def test_single(self):self.assertEqual(decide_spelling(solve(1,[(0,1,'a')]))['supported_sequence'],['a'])
    def test_partition_alternatives_retained(self):
        r=decide_spelling(solve(2,[(0,1,None),(1,2,'a'),(0,2,'a')]));self.assertEqual(r['supported_sequence'],['a']);self.assertFalse(r['graph_partition_unique'])
    def test_blank_multiple(self):self.assertEqual(decide_spelling(solve(2,[(0,1,None),(1,2,None),(0,2,None)]))['reason'],'BLANK')
    def test_censored(self):self.assertEqual(decide_spelling(solve(1,[(0,1,'a'),(0,1,'b')],1))['reason'],'CENSORED')
    def test_two_sequences(self):self.assertEqual(decide_spelling(solve(1,[(0,1,'a'),(0,1,'b')]))['reason'],'SEQUENCE_AMBIGUITY')
    def test_literal_labels(self):self.assertEqual(decide_spelling(solve(1,[(0,1,'ab')]))['supported_sequence'],['ab'])
    def test_no_path(self):self.assertEqual(decide_spelling(solve(1,[]))['reason'],'NO_PATH')
    def test_invalid(self):
        for g in [{},{'status':'bad'},solve(1,[(0,1,'a')])|{'retained_sequences_exhaustive':False},solve(1,[(0,1,'a')])|{'exact_route_count':2}]:
            with self.assertRaises(ValueError):decide_spelling(g)
