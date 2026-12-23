import unittest
from tools.E371_documented_roles import role,qualified,entries,graph,rank,ILLUSTRATION
def row(kind='Lz',t='okal',group='f71',locus='f71r.2',**kw):
    r=dict(locus_type=kind,strict_tokens=t.split('.'),flags=[],invalid_locus=False,boundaries=['certain']*(len(t.split('.'))-1),split='train',locus_id=locus,page=locus.split('.')[0],folio_group=group,locator='@');r.update(kw);return r
class Check(unittest.TestCase):
    def test_neutral_extraneous(self):self.assertEqual((role('L0'),role('Lx')),('NEUTRAL_SHORT','EXTRANEOUS'))
    def test_illustration(self):self.assertTrue(all(role(t)=='ILLUSTRATION' for t in ILLUSTRATION))
    def test_unknown_L(self):
        with self.assertRaises(ValueError):role('L1')
    def test_prose_other(self):self.assertEqual((role('P0'),role('P1'),role('Pb')),('PROSE','PROSE','OTHER'))
    def test_flags_invalid(self):
        for r in (row(flags=['truncated']),row(invalid_locus=True)):self.assertFalse(qualified(r))
    def test_uncertainty(self):self.assertFalse(qualified(row(boundaries=['uncertain'])))
    def test_protection(self):
        with self.assertRaises(ValueError):qualified(row(split='validation'))
    def test_single(self):self.assertTrue(entries([row()],'ZL')[0]['complete_single_illustration']);self.assertFalse(entries([row(kind='L0')],'ZL')[0]['complete_single_illustration'])
    def test_repeat(self):self.assertEqual(graph(entries([row(t='okal.okal')],'ZL'))[0]['role_support']['ILLUSTRATION']['occurrences'],2)
    def test_foldout(self):
        rs=[row(group='f85_f86',locus='f85r.1'),row(group='f85_f86',locus='f86v.1'),row('P0',group='f43'),row('P0',group='f44')];self.assertFalse(graph(entries(rs,'ZL'))[0]['candidate'])
    def test_candidate(self):
        rs=[row(group=g,kind=k) for g,k in [('f71','Lz'),('f72','Ls'),('f43','P0'),('f44','P0')]];self.assertTrue(graph(entries(rs,'ZL'))[0]['candidate'])
    def test_multiple_types(self):self.assertEqual(set(graph(entries([row('Lz'),row('Ls')],'ZL'))[0]['role_support']['ILLUSTRATION']['original_types']),{'Lz','Ls'})
    def test_rank(self):
        base=dict(role_support={'ILLUSTRATION':dict(groups=['a','b']),'PROSE':dict(groups=['c','d'])},illustration_prose_groups=['a','b','c','d'],candidate=True);self.assertEqual([n['token'] for n in rank([dict(base,token=t) for t in ('bb','a','ba')])],['a','ba','bb'])
if __name__=='__main__':unittest.main()
