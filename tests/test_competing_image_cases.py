import unittest
from src.statistics.competing_image_cases import select,rank

def e(i,rel,side,role,token,base='a',folio='f1',included=True,oid=None):
 return dict(id=i,occurrence_id=oid or i,relation=rel,side=side,line_role=role,token=token,base=base,folio_group=folio,included=included)
class SelectionTests(unittest.TestCase):
 def test_empty(self):self.assertEqual(len(select([])['slots']),12);self.assertTrue(all(x['event_id'] is None for x in select([])['slots']))
 def test_position_and_folio(self):
  r=select([e('r','RM','A','interior','ar'),e('m','RM','B','last','am',folio='f2')]);self.assertIsNone(r['slots'][0]['event_id'])
 def test_reverse_separate(self):
  r=select([e('r','RM','A','last','ar'),e('m','RM','B','interior','am')]);self.assertIsNone(r['slots'][0]['event_id']);self.assertEqual([q['event_id'] for q in r['slots'][-2:]],['m','r'])
 def test_excluded_never_selected(self):
  r=select([e('r','RM','A','interior','ar',included=False),e('m','RM','B','last','am')]);self.assertIsNone(r['slots'][0]['event_id'])
 def test_competing_strings(self):
  rows=[e('r','RM','A','interior','ar'),e('m1','RM','B','last','am',oid='m'),e('l','LM','A','interior','al'),e('m2','LM','B','last','am',oid='m')];r=select(rows);self.assertEqual(r['ambiguous_candidates'][0]['distinct_counterparts'],['al','ar']);self.assertIsNone(r['slots'][9]['event_id']);self.assertEqual(r,select(list(reversed(rows))))
 def test_duplicate_string_not_ambiguity(self):
  r=select([e('x','RM','A','interior','other'),e('m1','RM','B','last','am',oid='m'),e('y','LM','A','interior','other'),e('m2','LM','B','last','am',oid='m')]);self.assertEqual(r['ambiguous_candidates'],[])
 def test_hash_tie_key_and_duplicate_slots(self):
  self.assertEqual(rank('a'),rank('a'));r=select([e('r','RM','A','interior','ar'),e('m1','RM','B','last','am',oid='m'),e('l','LM','A','interior','al'),e('m2','LM','B','last','am',oid='m')]);ids=[q['event_id'] for q in r['slots'] if q['event_id']];self.assertLess(len(set(ids)),len(ids))
if __name__=='__main__':unittest.main()
