import unittest
from src.statistics.lazy_inverse_reading_decision_timed import decide
U=[0,1,2];A=['0','1']
def run(words,raw,queries=(),**kw):return decide(words,raw,U,A,queries=queries,**kw)
class Cases(unittest.TestCase):
    def test_empty_evidence(self):
        r=run([],[]);self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(r['witness']['full_completion_count'],120)
    def test_empty_lexicon(self):self.assertEqual(run([],['0'])['status'],'IMPOSSIBLE')
    def test_repeated_unit_exact(self):self.assertEqual(run([[0,0]],['01'])['status'],'IMPOSSIBLE')
    def test_injective_exact(self):self.assertEqual(run([[0,1]],['00'])['status'],'IMPOSSIBLE')
    def test_unbound_extension_reading(self):self.assertEqual(run([[0],[1],[2],[0,2]],['0','01','1'],[([1],'01')])['status'],'POSSIBLE')
    def test_shared_query_contradiction(self):self.assertEqual(run([[0],[1]],['0','1'],[([0],'0'),([0],'1')])['status'],'IMPOSSIBLE')
    def test_shared_query_positive(self):self.assertEqual(run([[0],[1]],['0','1'],[([0],'0'),([1],'1')])['status'],'POSSIBLE')
    def test_earlier_bindings_block_other_word(self):self.assertEqual(run([[0],[1],[0,1]],['0','1','01'],[([0,1],'1')])['status'],'IMPOSSIBLE')
    def test_node_cap_unknown(self):self.assertEqual(run([[0]],['0'],max_nodes=1)['status'],'UNKNOWN_CENSORED')
    def test_state_cap_unknown(self):self.assertEqual(run([[0]],['0'],max_states=1)['status'],'UNKNOWN_CENSORED')
    def test_capacity_zero(self):self.assertEqual(decide([],[],[0,1,2],['0'],max_codeword_length=2)['negative_certificate'],'COMMON_DOMAIN_CAPACITY')
    def test_cardinality_zero(self):self.assertEqual(run([[0]],['0','1'])['negative_certificate'],'DISTINCT_RAW_TYPES_EXCEED_LEXICAL_TYPES')
    def test_short_observation_zero(self):self.assertEqual(run([[0,1]],['0'])['negative_certificate'],'NO_LEXICAL_WORD_WITH_FEASIBLE_NONEMPTY_LENGTH')
    def test_missing_query_word_refused(self):
        with self.assertRaises(ValueError):run([[0]],['0'],[([1],'0')])
    def test_opaque_relabel(self):self.assertEqual(decide([[11],[29]],['0','1'],[11,29,7],A,queries=[([11],'0'),([29],'1')])['status'],'POSSIBLE')
    def test_queries_iterative_outer_stack(self):
        r=run([[0]],['0'],[([0],'0')]*128);self.assertEqual(r['status'],'POSSIBLE')
    def test_maximum_repeated_query_word_length(self):
        word=[0]*128;raw='0'*128
        self.assertEqual(run([word],[raw],[(word,raw)]*128)['status'],'POSSIBLE')

    def test_expired_budget_never_false_negative(self):
        r=run([[0]],['0'],max_seconds=1e-12);self.assertEqual(r['status'],'UNKNOWN_CENSORED');self.assertEqual(r['stop_reason'],'TIME_CAP')
    def test_invalid_wall_budget_refused(self):
        for limit in [0,-1,float('nan'),float('inf'),True,601]:
            with self.assertRaises(ValueError):run([[0]],['0'],max_seconds=limit)
    def test_elapsed_and_limit_retained(self):
        r=run([[0]],['0'],max_seconds=2);self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(r['time_limit_seconds'],2);self.assertGreaterEqual(r['seconds'],0)

if __name__=='__main__':unittest.main()
