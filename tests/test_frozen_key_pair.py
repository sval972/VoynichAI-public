import unittest
from src.statistics.frozen_key_pair import alignment,agreement_runs,describe
def w():return dict(words=['a','a','b'],rule_ids=['ID','R','ID'],emissions=['a','','b'],cipher_spans=[[0,1],[1,1],[1,2]],output='ab')
class TestFrozenKeyPair(unittest.TestCase):
    def test_zero(self):self.assertEqual(alignment([0,1],list('ab'),[0,1],w())['summary']['zero_emission_steps'],1)
    def test_boundary_dedup(self):self.assertEqual(alignment([0,1],list('ab'),[0,1],w())['boundaries'],[1])
    def test_id(self):self.assertEqual(alignment([0,1],list('ab'),[0,1],w())['summary']['ID_steps'],2)
    def test_coverage(self):self.assertEqual(alignment([0,1],list('ab'),[0,1],w())['positions'],[dict(step=0,offset=0),dict(step=2,offset=0)])
    def test_runs(self):self.assertEqual(agreement_runs([True,False,True,True]),[[0,1],[2,4]])
    def test_empty_runs(self):self.assertEqual(agreement_runs([False]),[])
    def test_bad_map(self):
        with self.assertRaises(ValueError):alignment([0,1],list('ab'),[0,0],w())
    def test_bad_span(self):
        q=w();q['cipher_spans'][2]=[0,1]
        with self.assertRaises(ValueError):alignment([0,1],list('ab'),[0,1],q)
    def test_wrong_output(self):
        with self.assertRaises(ValueError):alignment([0,1],list('ab'),[1,0],w())
    def test_pair(self):
        q=dict(mapping=[0,1],witness=w());p=[dict(unit_id=j,unit=u,profile=[j]) for j,u in enumerate('ab')];r=describe([0,1],list('ab'),q,q,p);self.assertEqual(r['summary']['differing_positions'],0);self.assertFalse(r['summary']['P1'])
