import unittest
from fractions import Fraction as F
from src.statistics.unseen_val_transport import require_scope,score_derived

class Prior:
    def first_mass(self,role):return F(1,4)
    def probability(self,word,role):return F(1,16)
def event(**kw):
    e=dict(group='f13',page='f13r',role='INTERIOR',analysis_role='validation',q=True,y=True,base=['b'],excluded=False)
    e.update(kw);return e

class TransportTests(unittest.TestCase):
    def setUp(self):
        self.prep=dict(protocol_sha256='protocol',groups=['f13'],pages=['f13r','f13v'])
        self.approval=dict(status='APPROVED_BY_HUMAN',protocol_sha256='protocol',code_freeze_sha256='code',train_fit_freeze_sha256='fit',groups=['f13'],pages=['f13r','f13v'],human_instruction='fixture only')
        self.model=dict(q_unit='q',y_unit='y',rawqy=[dict(role='INTERIOR',b=True,counts={'1':6,'0':2})])
    def test_exact_scope_authorization(self):
        self.assertTrue(require_scope(self.prep,'code','fit',self.approval))
        for k in ('protocol_sha256','code_freeze_sha256','train_fit_freeze_sha256','groups','pages','human_instruction'):
            changed=dict(self.approval);changed[k]='wrong' if k!='human_instruction' else ''
            with self.assertRaises(PermissionError):require_scope(self.prep,'code','fit',changed)
        with self.assertRaises(PermissionError):require_scope(self.prep,'code','fit',None)
    def test_reconstruction_factor_and_validation_role(self):
        r=score_derived(event(),self.model,Prior(),set(),set(),self.prep)
        self.assertEqual(r['word'],('q','b'));self.assertEqual(r['novelty'],'NEW_BASE')
        adjusted=F(6+5,8+20);self.assertEqual(F(r['binary_factor']),adjusted/F(1,4))
        self.assertEqual(r['analysis_role'],'validation');self.assertTrue(r['previous_end_binary_only'])
    def test_non_y_flag_does_not_invent_an_ending(self):
        r=score_derived(event(q=False,y=False),self.model,Prior(),set(),set(),self.prep)
        self.assertIsNone(r['previous_end']);self.assertEqual(r['word'],('b',))
    def test_excluded_qalone_retained_as_unsupported(self):
        r=score_derived(event(base=[],excluded=True),self.model,Prior(),set(),set(),self.prep)
        self.assertEqual(r['word'],('q',));self.assertEqual(r['novelty'],'NEW_UNSUPPORTED')
    def test_closed_group_or_role_refused(self):
        for kw in ({'group':'f57'},{'page':'f57v'},{'analysis_role':'train'},{'q':1},{'role':'UNKNOWN'},{'excluded':True}):
            with self.assertRaises(ValueError):score_derived(event(**kw),self.model,Prior(),set(),set(),self.prep)
