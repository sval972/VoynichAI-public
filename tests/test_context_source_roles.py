import unittest
from src.corpus.context_source_roles import allocate


class RolesTests(unittest.TestCase):
    def entry(self,name):return dict(name=name,path='files/'+name,type='dir',sha='s'+name,size=0)
    def test_whole_source_identity(self):
        r=allocate([self.entry('AlphaText')],'commit')['rows'][0];self.assertEqual(r['source_identity'],'commit:files/AlphaText:sAlphaText');self.assertFalse(r['values_exposed'])
    def test_prefix_roles_coupled_without_merging(self):
        r=allocate([self.entry('AlphaText'),self.entry('AlphaTextCommentary')],'c');self.assertEqual(r['groups'],1);self.assertEqual(len(r['rows']),2);self.assertEqual(r['rows'][0]['role'],r['rows'][1]['role'])
    def test_short_prefix_not_coupled(self):
        self.assertEqual(allocate([self.entry('Yoga'),self.entry('YogaBook')],'c')['groups'],2)
    def test_transitive_groups(self):
        self.assertEqual(allocate([self.entry('AlphaTextX'),self.entry('AlphaText'),self.entry('AlphaTextY')],'c')['groups'],1)
    def test_no_case_or_unicode_normalization(self):
        self.assertEqual(allocate([self.entry('AlphaText'),self.entry('alphatext')],'c')['groups'],2)
    def test_order_invariant_roles(self):
        a=[self.entry(n) for n in ['AlphaText','BetaBook','AlphaTextX']];x={r['path']:r['role'] for r in allocate(a,'c')['rows']};y={r['path']:r['role'] for r in allocate(a[::-1],'c')['rows']};self.assertEqual(x,y)
    def test_version_identity_separate_role_basis(self):
        a=allocate([self.entry('AlphaText')],'c')['rows'][0];b=allocate([self.entry('AlphaText')],'d')['rows'][0];self.assertEqual(a['role'],b['role']);self.assertNotEqual(a['source_identity'],b['source_identity'])
    def test_refuse_file_or_duplicate(self):
        a=self.entry('AlphaText')
        with self.assertRaises(ValueError):allocate([a,a],'c')
        with self.assertRaises(ValueError):allocate([dict(a,type='file')],'c')
