import unittest,copy
from tools.select_E749_case import select
def row(case,group,block=0):return dict(case=case,group_id=group,block_ordinal=block,disposition='READY',identity=False,actual=dict(count='1'),target='abcdefghijkl'*4)
class TestE749Selector(unittest.TestCase):
    def test_group_exclusion(self):
        rr=[row(0,'a'),row(2,'b'),row(1,'a'),row(3,'b'),row(4,'c')];inv={(r['case'],r['block_ordinal']):dict(status='EXACT') for r in rr};self.assertEqual(select(rr,inv)[0]['case'],4)
    def test_first_order(self):
        rr=[row(5,'b'),row(4,'a',2),row(4,'a',1)];inv={(r['case'],r['block_ordinal']):dict(status='EXACT') for r in rr};self.assertEqual(select(rr,inv)[0]['block_ordinal'],1)
    def test_no_fallback(self):self.assertIsNone(select([row(0,'a'),row(2,'b')],{})[0])
    def test_length(self):
        r=row(4,'c');r['target']='abcdefghijkl';self.assertIsNone(select([r],{(4,0):dict(status='EXACT')})[0])
    def test_inverse_censor(self):self.assertIsNone(select([row(4,'c')],{(4,0):dict(status='CENSORED')})[0])
    def test_immutable(self):
        rr=[row(4,'c')];old=copy.deepcopy(rr);select(rr,{(4,0):dict(status='EXACT')});self.assertEqual(rr,old)
