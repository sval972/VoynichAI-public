import unittest,copy
from tools.E372_source_contexts import project

def row(s,n,page='f88r'):
    return dict(source_id=s,locus_id=page+'.'+str(n),page=page,locus_number=n,split='train',segments=['okaiin'],locus_type='Lf',locator='@',folio_group='f88',raw_text='<!note>okaiin')
def node():
    return dict(token='okaiin',incidence=[dict(locus_id='f88r.2',page='f88r',token_index=0,locus_type='Lf',locator='@',physical_group='f88',role='ILLUSTRATION')])
class Fixtures(unittest.TestCase):
    def test_exact_preservation(self):
        rows=[row(s,n) for s in ('ZL','IT') for n in (1,2,3)];p=project(rows,node());self.assertEqual(p[0]['original_witness_rows']['ZL'],rows[1]);self.assertEqual(p[0]['numeric_source_neighbours']['IT']['previous'],rows[3])
    def test_protected(self):
        r=[row('ZL',2),row('IT',2)];r[0]['split']='test'
        with self.assertRaises(ValueError):project(r,node())
    def test_duplicate(self):
        r=[row('ZL',2),row('IT',2),row('ZL',2)]
        with self.assertRaises(ValueError):project(r,node())
    def test_missing_witness(self):
        with self.assertRaises(ValueError):project([row('ZL',2)],node())
    def test_wrong_position(self):
        n=node();n['incidence'][0]['token_index']=1
        with self.assertRaises(ValueError):project([row('ZL',2),row('IT',2)],n)
    def test_null_neighbours(self):
        p=project([row('ZL',2),row('IT',2)],node());self.assertEqual(p[0]['numeric_source_neighbours']['ZL'],dict(previous=None,following=None))
    def test_page_local(self):
        r=[row('ZL',2),row('IT',2),row('ZL',1,'f88v')];self.assertIsNone(project(r,node())[0]['numeric_source_neighbours']['ZL']['previous'])
    def test_multiple_incidence_and_prose(self):
        n=node();e=copy.deepcopy(n['incidence'][0]);e['role']='PROSE';n['incidence'].append(e);p=project([row('ZL',2),row('IT',2)],n);self.assertEqual(len(p),2);self.assertEqual(p[1]['numeric_source_neighbours'],{})
