import unittest,math
from src.statistics.partial_support_code_decision import PartialSupportModel
U=[0,1,2];A=['0','1']
def make(words,raw,**kw):return PartialSupportModel(words,raw,U,A,**kw)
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
    def test_prior_capacity_zero(self):self.assertEqual(PartialSupportModel([],[],U,['0'],max_codeword_length=2).check()['negative_certificate'],'COMMON_DOMAIN_CAPACITY')
    def test_full_bit_width_domain_two(self):
        m=PartialSupportModel([[0],[1]],['0','1'],[0,1],A,max_codeword_length=1);self.assertEqual(m.width,2);self.assertEqual(m.effective_domain,4);self.assertEqual(m.check()['status'],'POSSIBLE')
    def test_unary_domain_one(self):self.assertEqual(PartialSupportModel([[0]],['0'],[0],['0'],max_codeword_length=1).check()['status'],'POSSIBLE')
    def test_nonpower_effective_domain(self):m=make([[0],[1]],['0','1']);self.assertEqual(m.effective_domain,5);self.assertEqual(m.check()['status'],'POSSIBLE')
    def test_unicode_scalar_atoms_literal(self):self.assertEqual(PartialSupportModel([[0]],['א'],U,['א','ב']).check()['status'],'POSSIBLE')
    def test_unobserved_atom_changes_capacity(self):
        narrow=PartialSupportModel([[0]],['0'],[0,1],['0'],max_codeword_length=1);full=PartialSupportModel([[0]],['0'],[0,1],A,max_codeword_length=1);self.assertEqual(narrow.check()['status'],'IMPOSSIBLE');self.assertEqual(full.check()['status'],'POSSIBLE')
    def test_large_true_domain_not_enumerated(self):
        m=PartialSupportModel([[0]],['A'],U,list('ABCDEFGH'),max_codeword_length=5);r=m.check();self.assertEqual(m.domain,37448);self.assertEqual(m.effective_domain,4);self.assertEqual(r['witness']['full_completion_count'],math.perm(37447,2))
    def test_native_resource_limit_unknown(self):
        m=PartialSupportModel([[i] for i in range(32)],['0','1','00','01'],list(range(32)),A,max_codeword_length=8,resource_limit=1);self.assertEqual(m.check()['status'],'UNKNOWN_CENSORED')
    def test_missing_query_word_refused(self):
        with self.assertRaises(ValueError):make([[0]],['0']).check([([1],'0')])
    def test_surrogate_atom_refused(self):
        with self.assertRaises(ValueError):PartialSupportModel([],[],[0],['\ud800'])
    def test_32_unused_slots_capacity(self):
        m=PartialSupportModel([[0]],['0'],list(range(32)),A,max_codeword_length=8);r=m.check();self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(r['witness']['full_completion_count'],math.perm(509,31))
    def test_empty_observations_anonymous_bindings_dropped(self):
        r=make([[0],[1],[2]],[]).check();self.assertEqual(r['witness']['bindings'],[]);self.assertEqual(r['witness']['full_completion_count'],120)
    def test_opaque_relabeling(self):self.assertEqual(PartialSupportModel([[11],[29]],['0','1'],[11,29,7],A).check()['status'],'POSSIBLE')
    def test_long_equation_and_query_list(self):
        word=[0]*128;raw='0'*128;self.assertEqual(make([word],[raw]).check([(word,raw)]*128)['status'],'POSSIBLE')
    def test_compilation_time_unknown(self):self.assertEqual(make([[0]],['0'],max_compile_seconds=1e-12).check()['status'],'UNKNOWN_CENSORED')

    def test_aliases_allowed_with_extra_words(self):
        m=make([[0],[1],[2],[0,2]],['0','01','1'])
        self.assertFalse(m.closed_count)
        self.assertEqual(m.check([([1],'01'),([0,2],'01')])['status'],'POSSIBLE')
    def test_private_sentinel_not_other_units_value(self):
        m=make([[0],[1]],['0']);m.solver.add(m.variables[1]==m.sentinel_ids[0]);self.assertEqual(m.check()['status'],'IMPOSSIBLE')
    def test_sentinel_when_every_literal_value_in_pool(self):
        m=PartialSupportModel([[0,1,2,0],[3]],['00110'],[0,1,2,3],A)
        self.assertEqual(len(m.pool),m.domain)
        m.solver.add(m.variables[3]==m.sentinel_ids[3]);r=m.check([([0,1,2,0],'00110')])
        self.assertEqual(r['status'],'POSSIBLE');self.assertNotIn(3,dict(r['witness']['bindings']))
        self.assertEqual(r['witness']['full_completion_count'],3)
    def test_closed_count_implies_concrete_active_units(self):
        m=make([[0],[1]],['0','1']);self.assertTrue(m.closed_count)
        m.solver.add(m.variables[1]==m.sentinel_ids[1]);self.assertEqual(m.check()['status'],'IMPOSSIBLE')
    def test_count_refusal_certificate(self):
        m=make([[0]],['0','1']);self.assertEqual(m.check()['negative_certificate'],'MORE_RAW_TYPES_THAN_WORD_TYPES')
    def test_unused_inventory_not_forced_concrete(self):
        r=make([[0],[1]],['0','1']).check();self.assertEqual(r['status'],'POSSIBLE');self.assertIn(2,r['witness']['unassigned_units'])
    def test_no_observations_force_all_active_sentinels(self):
        m=make([[0],[1],[2]],[])
        for u in m.active:m.solver.add(m.variables[u]==m.sentinel_ids[u])
        r=m.check();self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(r['witness']['full_completion_count'],120)
    def test_equal_counts_do_not_require_unique_key(self):
        m=make([[0],[1]],['0','1'])
        self.assertEqual(m.check([([0],'0')])['status'],'POSSIBLE');self.assertEqual(m.check([([0],'1')])['status'],'POSSIBLE')

if __name__=='__main__':unittest.main()
