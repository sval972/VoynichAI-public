import unittest,copy
from src.corpus.fresh_known_key_control import select_fresh
def row(case,block=0,group=None,target=None):return dict(case=case,block_ordinal=block,group_id=group or f'G{case}',disposition='READY',identity=False,actual={'count':'1'},target=target or 'abcdefghijkl'*4)
def query(rows):return {(r['case'],r['block_ordinal']):{'status':'EXACT','result':{'count':'1'}} for r in rows}
class TestFreshKnownKeyControl(unittest.TestCase):
    def test_case_and_group_exclusion(self):
        rr=[row(0),row(1,group='G0'),row(2)];self.assertEqual(select_fresh(rr,query(rr))[0]['case'],2)
    def test_first_sorted_not_input_order(self):
        rr=[row(0),row(2,3),row(1,5),row(1,4)];r=select_fresh(rr,query(rr))[0];self.assertEqual((r['case'],r['block_ordinal']),(1,4))
    def test_no_fallback(self):
        rr=[row(0),row(1,target='a'*60)];self.assertIsNone(select_fresh(rr,query(rr))[0])
    def test_length_limits(self):
        rr=[row(0),row(1,target=('abcdefghijkl'*11)[:121]),row(2,target=('abcdefghijkl'*4)[:39]),row(3)];self.assertEqual(select_fresh(rr,query(rr))[0]['case'],3)
    def test_compatibility_and_identity_gates(self):
        rr=[row(0),row(1),row(2),row(3)];rr[1]['identity']=True;rr[2]['actual']['count']='0';self.assertEqual(select_fresh(rr,query(rr))[0]['case'],3)
    def test_inverse_censor_not_admitted(self):
        rr=[row(0),row(1),row(2)];q=query(rr);q[1,0]['status']='CENSORED';self.assertEqual(select_fresh(rr,q)[0]['case'],2)
    def test_source_group_required(self):
        rr=[row(1)]
        with self.assertRaises(ValueError):select_fresh(rr,query(rr))
    def test_inputs_unchanged(self):
        rr=[row(0),row(1)];before=copy.deepcopy(rr);select_fresh(rr,query(rr));self.assertEqual(rr,before)
