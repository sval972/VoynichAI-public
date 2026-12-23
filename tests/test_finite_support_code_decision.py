import unittest,math
from src.statistics.finite_support_code_decision import FiniteSupportModel
U=[0,1,2];A=['0','1']
def make(words,raw,**kw):return FiniteSupportModel(words,raw,U,A,**kw)
class Cases(unittest.TestCase):
    def test_empty_prior_all120_completions(self):self.assertEqual(make([],[]).check()['witness']['full_completion_count'],120)
    def test_empty_lexicon(self):self.assertEqual(make([],['0']).check()['status'],'IMPOSSIBLE')
    def test_repeated_unit_exact(self):self.assertEqual(make([[0,0]],['01']).check()['status'],'IMPOSSIBLE')
    def test_injective_exact(self):self.assertEqual(make([[0,1]],['00']).check()['status'],'IMPOSSIBLE')
    def test_shared_positive(self):self.assertEqual(make([[0],[1]],['0','1']).check([([0],'0'),([1],'1')])['status'],'POSSIBLE')
    def test_shared_contradiction(self):self.assertEqual(make([[0],[1]],['0','1']).check([([0],'0'),([0],'1')])['status'],'IMPOSSIBLE')
    def test_incremental_pop(self):
        m=make([[0],[1]],['0','1']);self.assertEqual(m.check([([0],'0'),([0],'1')])['status'],'IMPOSSIBLE');self.assertEqual(m.check()['status'],'POSSIBLE')
    def test_cut_cap_not_false_negative(self):
        m=make([[0,1]],['0011'],max_cut_attempts=1);r=m.check();self.assertEqual(r['status'],'UNKNOWN_CENSORED');self.assertEqual(r['native_status'],'NOT_RUN_COMPILATION_CENSORED')
    def test_row_cap_preserved(self):
        m=make([[0,1]],['001'],max_rows=1);self.assertEqual(m.check()['status'],'UNKNOWN_CENSORED');self.assertEqual(m.compilation()['partial_table_rows'],1)
    def test_pool_cap_preserved(self):
        m=make([[0]],['01'],max_pool_values=1);self.assertEqual(m.check()['status'],'UNKNOWN_CENSORED');self.assertEqual(m.compilation()['pool_values'],1)
    def test_prior_capacity_zero(self):self.assertEqual(FiniteSupportModel([],[],U,['0'],max_codeword_length=2).check()['negative_certificate'],'COMMON_DOMAIN_CAPACITY')
    def test_full_bit_width_domain_two(self):
        m=FiniteSupportModel([[0],[1]],['0','1'],[0,1],A,max_codeword_length=1);self.assertEqual(m.width,1);self.assertEqual(m.effective_domain,2);self.assertEqual(m.check()['status'],'POSSIBLE')
    def test_unary_domain_one(self):self.assertEqual(FiniteSupportModel([[0]],['0'],[0],['0'],max_codeword_length=1).check()['status'],'POSSIBLE')
    def test_nonpower_effective_domain(self):m=make([[0],[1]],['0','1']);self.assertEqual(m.effective_domain,5);self.assertEqual(m.check()['status'],'POSSIBLE')
    def test_unicode_scalar_atoms_literal(self):self.assertEqual(FiniteSupportModel([[0]],['א'],U,['א','ב']).check()['status'],'POSSIBLE')
    def test_unobserved_atom_changes_capacity(self):
        narrow=FiniteSupportModel([[0]],['0'],[0,1],['0'],max_codeword_length=1);full=FiniteSupportModel([[0]],['0'],[0,1],A,max_codeword_length=1);self.assertEqual(narrow.check()['status'],'IMPOSSIBLE');self.assertEqual(full.check()['status'],'POSSIBLE')
    def test_large_true_domain_not_enumerated(self):
        m=FiniteSupportModel([[0]],['A'],U,list('ABCDEFGH'),max_codeword_length=5);r=m.check();self.assertEqual(m.domain,37448);self.assertEqual(m.effective_domain,4);self.assertEqual(r['witness']['full_completion_count'],math.perm(37447,2))
    def test_native_resource_limit_unknown(self):
        m=FiniteSupportModel([[i] for i in range(32)],['0','1','00','01'],list(range(32)),A,max_codeword_length=8,resource_limit=1);self.assertEqual(m.check()['status'],'UNKNOWN_CENSORED')
    def test_missing_query_word_refused(self):
        with self.assertRaises(ValueError):make([[0]],['0']).check([([1],'0')])
    def test_surrogate_atom_refused(self):
        with self.assertRaises(ValueError):FiniteSupportModel([],[],[0],['\ud800'])
    def test_32_unused_slots_capacity(self):
        m=FiniteSupportModel([[0]],['0'],list(range(32)),A,max_codeword_length=8);r=m.check();self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(r['witness']['full_completion_count'],math.perm(509,31))
    def test_empty_observations_anonymous_bindings_dropped(self):
        r=make([[0],[1],[2]],[]).check();self.assertEqual(r['witness']['bindings'],[]);self.assertEqual(r['witness']['full_completion_count'],120)
    def test_opaque_relabeling(self):self.assertEqual(FiniteSupportModel([[11],[29]],['0','1'],[11,29,7],A).check()['status'],'POSSIBLE')
    def test_long_equation_and_query_list(self):
        word=[0]*128;raw='0'*128;self.assertEqual(make([word],[raw]).check([(word,raw)]*128)['status'],'POSSIBLE')
    def test_compilation_time_unknown(self):self.assertEqual(make([[0]],['0'],max_compile_seconds=1e-12).check()['status'],'UNKNOWN_CENSORED')
if __name__=='__main__':unittest.main()
