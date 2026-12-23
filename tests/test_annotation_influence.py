import unittest
from src.statistics.annotation_influence import comments,inventory,audit,MODELS
class AnnotationTests(unittest.TestCase):
 def test_boundaries_case(self):
  c=comments('raised text <!Raised.><$><!unraised><!raisedness><!not raised><!>')
  self.assertEqual([x['raised_mention'] for x in c],[True,False,False,True,False]);self.assertEqual(c[0]['start'],12)
 def test_unclosed(self):self.assertEqual(comments('a<!raised'),[])
 def test_multiple_and_offsets(self):
  raw='a<!x>b<!RAISED>c'
  for c in comments(raw):self.assertEqual(raw[c['start']:c['end']],'<!'+c['text']+'>')
 def test_no_holdout_access(self):
  self.assertEqual(inventory([dict(split='test',source_id='ZL'),dict(split='train',source_id='GC')]),[])
 def test_inventory(self):
  r=dict(split='train',source_id='ZL',locus_id='a',page='f1r',folio_group='f1',raw_text='x<!raised>')
  self.assertTrue(inventory([r])[0]['raised_mention'])
  with self.assertRaises(ValueError):inventory([r,r])
 def test_decomposition_and_lost_folios(self):
  def row(l,g,fold,base,line):return dict(locus_id=l,folio_group=g,fold=fold,token='ar',affected=True,losses={k:(line if k=='LINE' else base) for k in MODELS})
  z=audit([row('a','f1',0,2,1),row('b','f2',1,1,2)],{'a'})
  self.assertEqual(z['saved_bits']['all']['BASE'],0);self.assertIsNone(z['saved_bits']['marked_fraction']['BASE']);self.assertEqual(z['saved_bits']['marked']['BASE'],1);self.assertEqual(z['saved_bits']['unmarked']['BASE'],-1);self.assertEqual(z['lost_folios'],['f1']);self.assertIsNone(z['omitting_marked']['folds']['0']['mean_bpc']['BASE'])
 def test_empty(self):self.assertIsNone(audit([],set())['original']['mean_folio_bpc']['LINE'])
if __name__=='__main__':unittest.main()
