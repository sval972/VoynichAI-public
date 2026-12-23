import unittest
from copy import deepcopy
from src.statistics.image_case_audit import select,rank

def example(uid,role,c,gain=0,group='f24',agreement=True):
 return dict(id=uid,line_role=role,ending=c,gain=gain,folio_group=group,witness_agreement=agreement,standalone_compatible=True,base='a')
class CaseTests(unittest.TestCase):
 def frame(self):return [example('b','interior','r',-2),example('a','interior','r',-2),example('c','last','m',3,'f1'),example('d','last','r',1,'f1',False),example('e','interior','m')]
 def test_ties_and_extremes(self):
  s=select(self.frame());self.assertEqual(s[0]['event_id'],'a');self.assertEqual(s[1]['event_id'],'d');self.assertEqual(s[2]['event_id'],'c');self.assertEqual(s[3]['event_id'],'d')
 def test_score_independent_controls(self):
  f=self.frame();a=select(f)[6:]
  for i,e in enumerate(f):e['gain']=1000-777*i
  self.assertEqual(a,select(f)[6:])
 def test_order_independence(self):self.assertEqual(select(self.frame()),select(self.frame()[::-1]))
 def test_duplicate_slots_retained(self):
  s=select([example('x','interior','r')]);self.assertEqual(len(s),10);self.assertEqual(sum(x['event_id']=='x' for x in s),3)
 def test_missing_strata_explicit(self):self.assertTrue(all(x['event_id'] is None for x in select([])))
 def test_duplicate_frame_rejected(self):
  with self.assertRaises(ValueError):select([example('x','last','m')]*2)
 def test_pair_eligibility(self):
  f=self.frame();f[2]['standalone_compatible']=False;self.assertTrue(all(x['event_id'] is None for x in select(f)[4:6]))
 def test_hash_namespace(self):
  import hashlib
  self.assertEqual(rank('abc'),hashlib.sha256(b'E033-v1|abc').hexdigest())
if __name__=='__main__':unittest.main()
