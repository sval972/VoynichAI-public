import unittest
from src.corpus.manuscript_inventory import inventory
class ManuscriptInventoryTests(unittest.TestCase):
 def row(self,n,lib='L',shelf='S',role='train',line=2):return dict(line_number=line,fields=dict(filename=n,library=lib,Shelfmark=shelf,**{'test/train':role},script_type='style',Date=''))
 def entries(self,n):return [dict(path='dataset/'+n),dict(path='dataset/'+n.replace('.xml','.jpg'))]
 def test_unique_pair(self):
  z=inventory([self.row('a.xml')],self.entries('a.xml'),set());self.assertEqual(len(z['roster']),1);self.assertTrue(z['records'][0]['unique_pair_ready'])
 def test_exposed_group(self):self.assertEqual(inventory([self.row('a.xml')],self.entries('a.xml'),{('L','S')})['roster'],[])
 def test_shared_group_one_candidate(self):
  z=inventory([self.row('a.xml'),self.row('b.xml',line=3)],self.entries('a.xml')+self.entries('b.xml'),set());self.assertEqual(len(z['groups']),1);self.assertEqual(z['roster'][0]['filename'],'a.xml')
 def test_cross_role_closes_group(self):
  z=inventory([self.row('a.xml'),self.row('b.xml',role='test',line=3)],self.entries('a.xml')+self.entries('b.xml'),set());self.assertEqual(z['roster'],[]);self.assertEqual(z['summary']['cross_author_role_groups'],1)
 def test_unknown_role(self):self.assertEqual(inventory([self.row('a.xml',role='')],self.entries('a.xml'),set())['roster'],[])
 def test_incomplete_identity(self):
  z=inventory([self.row('a.xml',shelf='')],self.entries('a.xml'),set());self.assertEqual(z['groups'],[]);self.assertEqual(z['summary']['incomplete_identity_rows'],1)
 def test_duplicate_filename(self):
  z=inventory([self.row('a.xml'),self.row('a.xml',shelf='other',line=3)],self.entries('a.xml'),set());self.assertFalse(z['records'][0]['unique_pair_ready']);self.assertEqual(z['roster'],[])
 def test_duplicate_XML(self):self.assertEqual(inventory([self.row('a.xml')],self.entries('a.xml')+[dict(path='other/a.xml')],set())['roster'],[])
 def test_missing_JPEG(self):self.assertEqual(inventory([self.row('a.xml')],[dict(path='dataset/a.xml')],set())['roster'],[])
 def test_no_alias_merge(self):
  z=inventory([self.row('a.xml',shelf='S'),self.row('b.xml',shelf=' S',line=3)],self.entries('a.xml')+self.entries('b.xml'),set());self.assertEqual(len(z['groups']),2)
 def test_library_key(self):
  z=inventory([self.row('a.xml'),self.row('b.xml',lib='other',line=3)],self.entries('a.xml')+self.entries('b.xml'),set());self.assertEqual(len(z['groups']),2)
 def test_roster_four_and_sorted(self):
  rows=[self.row(f'{k}.xml',shelf=str(k),line=k+2) for k in range(5)];entries=[e for k in range(5) for e in self.entries(f'{k}.xml')];z=inventory(rows,entries,set());self.assertEqual(len(z['roster']),4);self.assertTrue(z['summary']['primary_structural_data_gate_pass'])
if __name__=='__main__':unittest.main()
