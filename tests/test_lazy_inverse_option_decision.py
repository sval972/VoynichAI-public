import unittest
from src.statistics.lazy_inverse_option_decision import decide_options
class OptionTests(unittest.TestCase):
    def run_case(self,words,groups,**kw):return decide_options(words,groups,[0,1,2],list('01'),**kw)
    def test_alternatives_are_not_all_required(self):self.assertEqual(self.run_case([[0]],[['0','1']])['status'],'POSSIBLE')
    def test_overlap_does_not_imply_distinct_words(self):self.assertEqual(self.run_case([[0]],[['0','1'],['1','10']])['status'],'POSSIBLE')
    def test_queries_share_key(self):self.assertEqual(self.run_case([[0]],[['0','1']],queries=[([0],'0'),([0],'1')])['status'],'IMPOSSIBLE')
    def test_distinct_words_can_have_alias_outputs(self):self.assertEqual(self.run_case([[1],[0,2]],[['01']],queries=[([1],'01'),([0,2],'01')])['status'],'POSSIBLE')
    def test_singleton_cardinality_gate(self):self.assertEqual(self.run_case([[0]],[['0'],['1']])['negative_certificate'],'DISTINCT_SINGLETON_RAWS_EXCEED_DICTIONARY')
    def test_unused_units_count(self):
        r=self.run_case([[0]],[['0']]);self.assertEqual(r['witness']['unassigned_units'],[1,2]);self.assertEqual(r['witness']['full_completion_count'],20)
    def test_capacity_impossible(self):self.assertEqual(decide_options([[0]],[['0']],list(range(7)),list('01'))['negative_certificate'],'COMMON_DOMAIN_CAPACITY')
    def test_scalar_renaming(self):self.assertEqual(decide_options([[0],[1]],[['\ue300','\ue301']],[0,1],['\ue300','\ue301'])['status'],'POSSIBLE')
    def test_node_censorship(self):self.assertEqual(self.run_case([[0],[1]],[['01']],max_nodes=1)['status'],'UNKNOWN_CENSORED')
    def test_time_censorship(self):self.assertEqual(self.run_case([[0],[1]],[['01']],max_seconds=1e-12)['stop_reason'],'TIME_CAP')
    def test_empty_observations(self):self.assertEqual(self.run_case([],[])['witness']['full_completion_count'],120)
    def test_invalid_option_and_query(self):
        for groups,queries in [([[]],[]),([['0']], [([0],'1')]),([['x']],[])]:
            with self.assertRaises(ValueError):self.run_case([[0]],groups,queries=queries)
if __name__=='__main__':unittest.main()
