import unittest
from src.statistics.constrained_evaluation import metrics
class MetricTests(unittest.TestCase):
 def test_type_occurrence_difference(self):
  rows=[dict(token_id=str(i),book='b',block=0,target=t,ciphertext=c) for i,(t,c) in enumerate([('ab','\ue000\ue001'),('ba','\ue001\ue000')])];m,p=metrics(rows,[0,1],['a','b'],[0,1],{'ab':['ab','ba']});self.assertEqual(m['counts']['type_hits'],1);self.assertEqual(m['counts']['bag_hit'],2);self.assertEqual(m['counts']['correct'],1)
 def test_final_count(self):
  rows=[dict(token_id='a',book='b',block=0,target='ךך',ciphertext='\ue001\ue001')];m,p=metrics(rows,[0,1],['א','ך'],[0,1],{} ,True);self.assertEqual(m['final_count_violations'],1)
