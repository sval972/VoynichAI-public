import unittest
from src.statistics.smt_inverse_strings import StringInverseModel
U=[0,1,2];A=['0','1']
def make(words,raw,**kw):return StringInverseModel(words,raw,U,A,**kw)
class Cases(unittest.TestCase):
    def test_empty_evidence_capacity(self):self.assertEqual(make([],[]).check()['witness']['full_completion_count'],120)
    def test_empty_dictionary(self):self.assertEqual(make([],['0']).check()['status'],'IMPOSSIBLE')
    def test_repeat_equality(self):self.assertEqual(make([[0,0]],['01']).check()['status'],'IMPOSSIBLE')
    def test_injectivity(self):self.assertEqual(make([[0,1]],['00']).check()['status'],'IMPOSSIBLE')
    def test_shared_positive(self):self.assertEqual(make([[0],[1]],['0','1']).check([([0],'0'),([1],'1')])['status'],'POSSIBLE')
    def test_shared_contradiction(self):self.assertEqual(make([[0],[1]],['0','1']).check([([0],'0'),([0],'1')])['status'],'IMPOSSIBLE')
    def test_incremental_pop_preserved(self):
        m=make([[0],[1]],['0','1']);self.assertEqual(m.check([([0],'0'),([0],'1')])['status'],'IMPOSSIBLE');self.assertEqual(m.check([([0],'0')])['status'],'POSSIBLE')
    def test_unknown_is_unknown(self):self.assertEqual(make([[0],[1]],['0','1'],resource_limit=1).check()['status'],'UNKNOWN_CENSORED')
    def test_unused_words_allowed(self):self.assertEqual(make([[0],[1],[0,0,0]],['0']).check()['status'],'POSSIBLE')
    def test_capacity_zero(self):self.assertEqual(StringInverseModel([],[],U,['0'],max_codeword_length=2).check()['status'],'IMPOSSIBLE')
    def test_opaque_relabel(self):self.assertEqual(StringInverseModel([[11],[29]],['0','1'],[11,29,7],A).check()['status'],'POSSIBLE')
    def test_ascii_scope_refused(self):
        with self.assertRaises(ValueError):StringInverseModel([[0]],['א'],[0],['א'])
    def test_existing_query_scope(self):
        with self.assertRaises(ValueError):make([[0]],['0']).check([([1],'0')])
    def test_graphic_quote_backslash_are_literal(self):
        m=StringInverseModel([[0,1]],['"\\'],[0,1],['"','\\']);self.assertEqual(m.check()['status'],'POSSIBLE')
    def test_32_inventory_unused_capacity(self):
        m=StringInverseModel([[0]],['0'],list(range(32)),A,max_codeword_length=8);r=m.check();self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(len(r['witness']['unassigned_units']),31)
    def test_parameters_no_unbounded_timeout(self):
        with self.assertRaises(ValueError):make([],[],timeout_ms=0)
if __name__=='__main__':unittest.main()
