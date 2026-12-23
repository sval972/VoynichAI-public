import unittest
from src.corpus.foldout_mapping import surface_groups,validate_box,canvas_by_id
class MappingTests(unittest.TestCase):
 def test_alias(self):self.assertEqual(surface_groups(['f101v1'],{'f101':dict(split='train',pages=['f101v'])})['f101v1']['canonical_page'],'f101v')
 def test_nontraining(self):
  for split in ['validation','test']:
   with self.assertRaises(ValueError):surface_groups(['f1r'],{'f1':dict(split=split,pages=['f1r'])})
 def test_unknown(self):
  with self.assertRaises(ValueError):surface_groups(['f2r'],{'f1':dict(split='train',pages=['f1r'])})
 def test_ambiguous(self):
  with self.assertRaises(ValueError):surface_groups(['f1r'],{g:dict(split='train',pages=['f1r']) for g in ['a','b']})
 def test_envelope(self):
  self.assertTrue(validate_box([500,150,2600,3600],[500,150,2600,3600]))
  for b in [[499,150,600,160],[500,149,600,160],[500,150,2601,160],[500,150,600,3601],[500,150,500,160],[500.,150,600,160]]:
   with self.assertRaises(ValueError):validate_box(b,[500,150,2600,3600])
 def test_canvas_id(self):self.assertEqual(canvas_by_id([{'canvas_id':'x/123'}],'123')['canvas_id'],'x/123')
 def test_duplicate_canvas(self):
  with self.assertRaises(ValueError):canvas_by_id([{'canvas_id':'x/123'}]*2,'123')
 def test_missing_canvas(self):
  with self.assertRaises(ValueError):canvas_by_id([{'canvas_id':'x/1234'}],'123')
if __name__=='__main__':unittest.main()
