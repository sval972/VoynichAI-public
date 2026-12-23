import unittest
from src.statistics.root_branching_diagnostic import root_rows,profile
def rec(w,r='ID',p='',emission=None):return dict(incoming_prefix='',word=w,rule_id=r,emission=w if emission is None else emission,outgoing_prefix=p)
class TestRootBranchingDiagnostic(unittest.TestCase):
    def test_repeated_cipher_rejects_different_units(self):
        self.assertEqual([r['word'] for r in root_rows([rec('aa'),rec('ab'),rec('bb')],[0,0],['a','b'],set(),[0],('aa','ID','aa'))],['aa','bb'])
    def test_distinct_cipher_rejects_repeated_units(self):
        self.assertEqual([r['word'] for r in root_rows([rec('aa'),rec('ab'),rec('ba')],[0,1],['a','b'],set(),[0,1],('ab','ID','ab'))],['ab','ba'])
    def test_reference_not_filter(self):
        rows=root_rows([rec('a'),rec('b')],[0],['a','b'],set(),[0],('a','ID','a'));self.assertEqual(len(rows),2);self.assertEqual([r['reference_map_consistent'] for r in rows],[True,False])
    def test_duplicate_labelled_edges(self):
        rows=root_rows([rec('a','R1'),rec('a','R2')],[0,0],['a','b'],{0},[0],('a','R1','a'));p=profile(rows)['counts'];self.assertEqual(p['distinct_child_states'],1);self.assertEqual(p['duplicate_nonterminal_labelled_edges'],1);self.assertEqual(p['retained_distinct_child_states'],1)
    def test_pending_prefix_distinguishes_children(self):
        rows=root_rows([rec('a','R1'),rec('a','R2','b')],[0,0],['a','b'],set(),[0],('a','R1','a'));self.assertEqual(profile(rows)['counts']['distinct_child_states'],2)
    def test_raw_completions_not_truth(self):
        row=root_rows([rec('a')],[0,1,2],list('abcd'),set(),[0,1,2],('a','ID','a'))[0];self.assertEqual(row['raw_injective_key_completions'],'6');self.assertEqual(row['bound_labels'],1)
    def test_terminal_requires_empty_pending(self):
        rows=root_rows([rec('ab','R1'),rec('ab','R2','a')],[0,1],list('ab'),{0},[0,1],('ab','R1','ab'));self.assertEqual([r['terminal'] for r in rows],[True,False])
    def test_empty_root_emission_excluded(self):
        self.assertEqual(root_rows([rec('a',emission='')],[0],list('ab'),set(),[0],('a','ID','')),[])
    def test_input_domain_guard(self):
        with self.assertRaises(ValueError):root_rows([], [1],list('ab'),set(),[0,1],('a','ID','a'))
    def test_reference_injectivity_guard(self):
        with self.assertRaises(ValueError):root_rows([], [0,1],list('ab'),set(),[0,0],('a','ID','a'))
    def test_retention_and_knownfirst(self):
        rows=root_rows([rec('a'),rec('b')],[0,1],list('ab'),{1},[0,1],('a','ID','a'));p=profile(rows)['counts'];self.assertEqual(p['retained_reference_consistent_edges'],0);self.assertEqual(p['known_successful_first_edges'],1);self.assertEqual(p['retained_known_successful_first_edges'],0)
