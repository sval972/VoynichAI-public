import unittest,copy
from tools.E363_same_clock_labels import select,next_extra
def pair(i,clock='!10:00',page='f71r',plain=True):return dict(locus_id=page+'.'+str(i),page=page,ZL_readiness=dict(clock_like_comments=[clock]),both_plain=plain,plain_equal=plain)
class Clock(unittest.TestCase):
    def test_exact(self):self.assertEqual(select([pair(2)])[0]['locus_id'],'f71r.2')
    def test_substring(self):self.assertEqual(select([pair(2,'!10:000')]),[])
    def test_other_page(self):self.assertEqual(select([pair(2,page='f72r')]),[])
    def test_order(self):self.assertEqual([p['locus_id'] for p in select([pair(12),pair(2),pair(5)])],['f71r.2','f71r.5','f71r.12'])
    def test_uncertainty_retained(self):
        found=select([pair(2),pair(3,plain=False)]);self.assertEqual(len(found),2);self.assertIsNone(next_extra(found))
    def test_no_mutation(self):
        p=[pair(2),pair(3)];old=copy.deepcopy(p);q=select(p);q[0]['page']='other';self.assertEqual(p,old)
