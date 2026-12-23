import unittest,copy
from src.corpus.native_causal_pairs import adjacent_native_pairs
def row(i,index=None,view='Z',group='g',page='p',locus='l',word='ab'):
 return dict(E263_prediction_index=i if index is None else index,view=view,group=group,original_reference=dict(input_row=dict(folio_group=group,page=page,locus_id=locus,token_index=i,token=word)))
def pairs(rr):return adjacent_native_pairs(rr,('Z','I'),('g','h'))
class NativePairsTests(unittest.TestCase):
 def test_consecutive_retained(self):rr=[row(0),row(1,word='bc')];p=pairs(rr);self.assertEqual(len(p),1);self.assertEqual((p[0]['previous'],p[0]['target']),('ab','bc'));self.assertIs(p[0]['previous_reference'],rr[0]);self.assertIs(p[0]['target_reference'],rr[1])
 def test_gap_not_bridged(self):self.assertEqual(pairs([row(0),row(2)]),[])
 def test_locus_not_bridged(self):self.assertEqual(pairs([row(0),row(1,locus='other')]),[])
 def test_page_not_bridged(self):self.assertEqual(pairs([row(0),row(1,page='other')]),[])
 def test_witness_not_bridged(self):self.assertEqual(pairs([row(0),row(1,view='I')]),[])
 def test_group_not_bridged(self):self.assertEqual(pairs([row(0),row(1,group='h')]),[])
 def test_duplicate_key_or_source_id(self):
  for rr in ([row(0),row(0,index=2)],[row(0),row(1,index=0)]):
   with self.assertRaises(ValueError):pairs(rr)
 def test_bad_index(self):
  for i in (True,-1,.5):
   with self.assertRaises(ValueError):pairs([row(i)])
 def test_input_order_and_retention(self):rr=[row(2),row(0),row(1)];old=copy.deepcopy(rr);p=pairs(rr);self.assertEqual([x['previous_token_index'] for x in p],[0,1]);self.assertEqual([x['previous_selected_index'] for x in p],[1,2]);self.assertEqual(rr,old)
 def test_closed_roles_and_spelling(self):
  for r in (row(0,view='VAL'),row(0,group='held'),row(0,word='A'),row(0,word=''),row(0,page='')):
   with self.assertRaises(ValueError):pairs([r])
