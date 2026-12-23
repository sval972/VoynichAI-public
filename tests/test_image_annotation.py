import copy,unittest
from src.imaging.annotation import validate_annotation,region_local_box

def fixture():
 h='a'*64
 return dict(schema_version='voynich-candidate-geometry-1',source=dict(path='fixture',sha256=h,dimensions=[100,80],folio_group='f15',split='train'),crop=dict(id='x',locus_id='f15v.1',box=[10,20,90,70]),witnesses=[dict(source_id=s,ledger_path='fixture',ledger_sha256=h,record_index=i,raw_source_lines=s,source_sha256=h) for i,s in enumerate(['IT','ZL'])],regions=[dict(id='line',role='target-line-vicinity',box=[10,20,90,70],status='candidate',note='broad vicinity'),dict(id='uncertain',role='neighbor-line-contamination',box=[20,50,80,70],status='candidate',note='overlapping ink')],attribution='primed-assistant',certified_image_labels=False,masking_allowed=False)
class AnnotationTests(unittest.TestCase):
 def test_overlap_kept(self):self.assertTrue(validate_annotation(fixture()))
 def test_local_coordinates(self):self.assertEqual(region_local_box(fixture()['regions'][1],fixture()['crop']),[10,30,70,50])
 def test_certification_rejected(self):
  a=fixture();a['certified_image_labels']=True
  with self.assertRaises(ValueError):validate_annotation(a)
 def test_mask_rejected(self):
  a=fixture();a['masking_allowed']=True
  with self.assertRaises(ValueError):validate_annotation(a)
 def test_extra_truth_label_rejected(self):
  a=fixture();a['regions'][0]['character']='r'
  with self.assertRaises(ValueError):validate_annotation(a)
 def test_test_split_rejected(self):
  a=fixture();a['source']['split']='test'
  with self.assertRaises(ValueError):validate_annotation(a)
 def test_unknown_page_rejected(self):
  a=fixture();a['source']['folio_group']='f104'
  with self.assertRaises(ValueError):validate_annotation(a)
 def test_missing_witness_rejected(self):
  a=fixture();a['witnesses'].pop()
  with self.assertRaises(ValueError):validate_annotation(a)
 def test_region_padding_rejected(self):
  a=fixture();a['regions'][1]['box']=[5,50,80,70]
  with self.assertRaises(ValueError):validate_annotation(a)
 def test_duplicate_id_rejected(self):
  a=fixture();a['regions'][1]['id']='line'
  with self.assertRaises(ValueError):validate_annotation(a)
 def test_bad_hash_rejected(self):
  a=fixture();a['source']['sha256']='unknown'
  with self.assertRaises(ValueError):validate_annotation(a)
 def test_missing_uncertainty_rejected(self):
  a=fixture();a['regions'].pop()
  with self.assertRaises(ValueError):validate_annotation(a)
if __name__=='__main__':unittest.main()