import unittest,math
from src.statistics.dictionary_dag_code_decision import DictionaryDAGModel
class DictionaryDAGDecisionTests(unittest.TestCase):
    def model(self,words,groups,**kw):return DictionaryDAGModel(words,groups,[0,1,2],list('01'),**kw)
    def test_alternative_not_conjunction(self):self.assertEqual(self.model([[0]],[['0','1']]).check()['status'],'POSSIBLE')
    def test_overlap_allows_unused_words_and_units(self):
        r=self.model([[0]],[['0','1'],['1','10']]).check();self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(len(r['witness']['bindings']),1);self.assertEqual(r['witness']['full_completion_count'],20)
    def test_queries_couple_one_function(self):self.assertEqual(self.model([[0]],[['0','1']]).check([([0],'0'),([0],'1')])['status'],'IMPOSSIBLE')
    def test_word_aliases_allowed(self):self.assertEqual(self.model([[1],[0,2]],[['01']]).check([([1],'01'),([0,2],'01')])['status'],'POSSIBLE')
    def test_capacity_not_invented(self):self.assertEqual(DictionaryDAGModel([[0]],[['0']],list(range(7)),list('01')).check()['status'],'IMPOSSIBLE')
    def test_unicode_extra_atom_original_count(self):
        r=DictionaryDAGModel([[0]],[['\ue300']],[0,1,2],['\ue300','\ue301','\ue302']).check();self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(r['witness']['full_completion_count'],110)
    def test_empty_language_and_observations(self):self.assertEqual(self.model([],[]).check()['witness']['full_completion_count'],120)
    def test_repeat_word_cannot_be_too_short(self):
        m=self.model([[0],[1],[2],[0,0,0]],[['00']]);self.assertEqual(m.check()['status'],'POSSIBLE');self.assertEqual(m.check([([0,0,0],'00')])['status'],'IMPOSSIBLE')
    def test_compilation_cap_is_not_negative(self):self.assertEqual(self.model([[0],[0,1]],[['01']],max_product_states=1).check()['status'],'UNKNOWN_CENSORED')
    def test_compile_time_cap(self):self.assertEqual(self.model([[0]],[['0']],max_compile_seconds=1e-12).check()['status'],'UNKNOWN_CENSORED')
    def test_invalid_query_rejected(self):
        m=self.model([[0]],[['0']])
        for qs in [[([1],'0')],[([0],'1')],[([True],'0')]]:
            with self.assertRaises(ValueError):m.check(qs)
    def test_large_original_domain_not_materialized(self):
        alphabet=list('01')+[chr(0xe400+i) for i in range(240)];r=DictionaryDAGModel([[0]],[['0']],[0,1,2],alphabet).check();self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(r['compilation']['true_domain_size'],58806);self.assertEqual(r['witness']['full_completion_count'],math.perm(58805,2))
if __name__=='__main__':unittest.main()
