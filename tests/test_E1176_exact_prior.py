import math,unittest
from unittest.mock import patch
from tools.E1176_exact_prior_adapter import production_prior,audit_prior,ProductionState,AuditState
from tools import C19_E1176_exception as proposed
from tests.test_lexical_successor import kernels,tables,p,o

class ExactPriorTests(unittest.TestCase):
    def test_decoders_agree_and_represent_same_number(self):
        for raw,value in [('3/5',.6),('2/5',.4),('1/3',1/3),('0003/5',.6),('1/999',1/999),(.4,.4),(.6,.6)]:
            self.assertEqual(production_prior(raw),value);self.assertEqual(audit_prior(raw),value)
    def test_invalid_priors_rejected_by_both(self):
        for raw in ['0/5','5/5','6/5','3/0','3/05','-3/5','3 /5','3/5 ','3/5/7','NaN','1e-1','1'*129+'/5',0,1,True,None,math.nan,math.inf]:
            for decode in (production_prior,audit_prior):
                with self.subTest(raw=raw,decode=decode.__name__):
                    with self.assertRaises(ValueError):decode(raw)
    def test_all_word_records_and_filters_unchanged(self):
        for original,wrapped,module in [(p.State,ProductionState,p),(o.State,AuditState,o)]:
            decimal=original(tables(module),kernels(),.6);rational=wrapped(tables(module),kernels(),'3/5')
            for i,w in enumerate(['aa','ab','ba','bb']):
                a=decimal.predict(w,4-i,None if i==0 else ['aa','ab','ba'][i-1]);b=rational.predict(w,4-i,None if i==0 else ['aa','ab','ba'][i-1])
                self.assertEqual(a,b);decimal.observe(a);rational.observe(b)
            self.assertEqual(decimal.joint_logs(),rational.joint_logs())
    def test_absent_grant_refuses_before_native_or_marker(self):
        with patch.object(proposed,'AUTH','data/metadata/NO_SUCH_ACTUAL_HUMAN_GRANT.json'),patch.object(proposed,'Reader',side_effect=AssertionError('Native reader must not start')):
            with self.assertRaises(PermissionError):proposed.main()
        self.assertFalse((proposed.R/proposed.OUT).exists())

if __name__=='__main__':unittest.main()
