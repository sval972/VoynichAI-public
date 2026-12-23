import unittest
from src.corpus.cohort_contract import cohort
class CohortTests(unittest.TestCase):
 def candidates(self):return [dict(documentary_key=['L',str(k)],filename=f'{k}.xml',author_role='train',new_pixels_or_text_acquired=False) for k in range(9)]
 def test_roles(self):self.assertEqual([z['role'] for z in cohort(self.candidates(),set(),set())],['FIT']*4+['CAL']*2+['FINAL_GROUPS']*2+['UNSELECTED_CLOSED'])
 def test_source_identity_preserved(self):
  c=self.candidates();out=cohort(c,set(),set());self.assertEqual([z['source'] for z in out],c)
 def test_closure(self):
  out=cohort(self.candidates(),set(),set());self.assertTrue(all(not z['source_CONTENT_loaded'] and not z['selected_JPEG_loaded'] for z in out))
 def test_too_small(self):
  with self.assertRaises(ValueError):cohort(self.candidates()[:7],set(),set())
 def test_duplicate_key(self):
  c=self.candidates();c[1]['documentary_key']=c[0]['documentary_key']
  with self.assertRaises(ValueError):cohort(c,set(),set())
 def test_duplicate_filename(self):
  c=self.candidates();c[1]['filename']=c[0]['filename']
  with self.assertRaises(ValueError):cohort(c,set(),set())
 def test_unsorted(self):
  with self.assertRaises(ValueError):cohort(self.candidates()[::-1],set(),set())
 def test_exposed(self):
  with self.assertRaises(ValueError):cohort(self.candidates(),{('L','0')},set())
 def test_mixed(self):
  with self.assertRaises(ValueError):cohort(self.candidates(),set(),{('L','0')})
 def test_authorrole(self):
  c=self.candidates();c[0]['author_role']='test'
  with self.assertRaises(ValueError):cohort(c,set(),set())
 def test_prior_content(self):
  c=self.candidates();c[0]['new_pixels_or_text_acquired']=True
  with self.assertRaises(ValueError):cohort(c,set(),set())
 def test_blank_identity(self):
  c=self.candidates();c[0]['documentary_key']=['L','']
  with self.assertRaises(ValueError):cohort(c,set(),set())
if __name__=='__main__':unittest.main()
