import unittest
from src.statistics.concordant_image_selection import select,event_id,rank
def row(i,category='SUPPORTED',page='f1r',locus=None):return dict(token_index=i,left_reference=dict(input_row=dict(page=page,locus_id=locus or page+'.1',token_index=i)),diagnoses=dict(v2=dict(category=category)))
FAIL='KNOWN_CHARACTERS_DEAD_END'
class SelectionTests(unittest.TestCase):
    def test_empty(self):self.assertEqual(select([],['f1r']),[dict(page='f1r',failure_id=None,control_id=None)])
    def test_failure(self):a=row(1,FAIL);self.assertEqual(select([a],['f1r'])[0]['failure_id'],event_id(a))
    def test_nearest(self):a=row(2,FAIL);b=row(1);c=row(4);self.assertEqual(select([a,b,c],['f1r'])[0]['control_id'],event_id(b))
    def test_tie_lower(self):a=row(2,FAIL);b=row(1);c=row(3);self.assertEqual(select([c,a,b],['f1r'])[0]['control_id'],event_id(b))
    def test_wrong_line_excluded(self):a=row(2,FAIL);b=row(1,locus='f1r.2');self.assertIsNone(select([a,b],['f1r'])[0]['control_id'])
    def test_absent_not_failure(self):self.assertIsNone(select([row(2,'OUTSIDE_CHARACTER_INVENTORY')],['f1r'])[0]['failure_id'])
    def test_order_invariance(self):a=[row(1,FAIL),row(3,FAIL),row(2)];self.assertEqual(select(a,['f1r']),select(a[::-1],['f1r']))
    def test_hash_choice(self):a=[row(i,FAIL) for i in range(5)];self.assertEqual(select(a,['f1r'])[0]['failure_id'],event_id(min(a,key=rank)))
    def test_page_order(self):self.assertEqual([r['page'] for r in select([],['f2r','f1r'])],['f2r','f1r'])
    def test_duplicate(self):
        with self.assertRaises(ValueError):select([row(1),row(1)],['f1r'])
    def test_page_duplicate(self):
        with self.assertRaises(ValueError):select([],['f1r','f1r'])
if __name__=='__main__':unittest.main()
