from fractions import Fraction
import unittest,copy
from src.statistics.exact_char_prior import fit_prior,ExactCharPrior,EOS,UNK,read_fraction
from src.statistics.finite_prior_reader import rank_literal_lattice,rank_source_rows
from src.corpus.supplied_context_lattice import build_lattice
def v(s):return dict(kind='LETTER_OR_CHUNK',value=s)
def lm(strings=['a','b'],order=2,extra='abhkstäx'):return ExactCharPrior(fit_prior(strings,order,extra))
class Tests(unittest.TestCase):
    def test_count_eos(self):m=fit_prior(['ab',''],0,'ab');self.assertEqual(dict(m['context_counts'][0]['outcomes'])[EOS],2)
    def test_exact_probability(self):
        p=ExactCharPrior(fit_prior(['a'],0,'a'));self.assertEqual(p.probability((),'a'),Fraction(11,23))
    def test_probabilities_sum_one(self):
        p=lm();self.assertEqual(sum(p.probability(p.initial(),c) for c in p.alphabet),1)
    def test_unseen_context_uniform(self):
        p=lm();self.assertEqual(p.probability(('x','x'),'a'),Fraction(1,p.V))
    def test_unk(self):p=lm();self.assertEqual(p.probability(p.initial(),'Ω'),p.probability(p.initial(),UNK))
    def test_source_alphabet_unseen_positive(self):p=lm(['a'],extra='az');self.assertIn('z',p.alphabet);self.assertGreater(p.score('z'),0)
    def test_eos_can_favor_longer(self):p=lm(['ab']*20,extra='ab');self.assertGreater(p.score('ab'),p.score('a'))
    def test_exact_tie_retained(self):
        r=rank_literal_lattice(build_lattice(['u'],{'u':[v('A'),v('B')]}),lm());self.assertEqual(r['status'],'AMBIGUOUS_PRIOR_TOP');self.assertEqual(set(r['top_projected_strings']),{'a','b'})
    def test_biased_prior_wrong_possible(self):
        r=rank_literal_lattice(build_lattice(['u'],{'u':[v('A'),v('Ä')]}),lm(['a']*20,extra='aä'));self.assertEqual(r['top_projected_strings'],['a']);self.assertNotIn('ä',r['top_projected_strings'])
    def test_unknown_never_filled(self):self.assertEqual(rank_literal_lattice(build_lattice(['u'],{}),lm())['status'],'ABSTAIN_PARTIAL')
    def test_correlated_repeat(self):
        k={'u':[v('H'),v('K')],':':[dict(kind='CONTEXT_OPERATOR',value='REPEAT_PREVIOUS_CONSONANT')]};r=rank_literal_lattice(build_lattice(['u',':'],k),lm(['hk']*20));self.assertTrue(set(r['top_projected_strings'])<={'hh','kk'})
    def test_multiletter(self):
        r=rank_literal_lattice(build_lattice(['u'],{'u':[v('SCH')]}),lm());self.assertEqual(r['top_projected_strings'],['sch'])
    def test_epsilon_space(self):self.assertEqual(rank_literal_lattice(build_lattice(['s'],{'s':[dict(kind='SPACE_OUTPUT',value='SPACE')]}),lm())['top_projected_strings'],[''])
    def test_duplicate_paths_same_output_not_tie(self):
        k={'f':[v('X'),dict(kind='SPACE_OUTPUT',value='SPACE')]};r=rank_literal_lattice(build_lattice(['f','f'],k),lm(['x']*20,extra='x'));self.assertEqual(r['status'],'UNIQUE_PRIOR_TOP');self.assertEqual(r['top_projected_strings'],['x'])
    def test_score_path_includes_eos(self):
        p=lm();r=rank_literal_lattice(build_lattice(['a'],{'a':[v('A')]}),p);self.assertEqual(read_fraction(r['best_score']),p.score('a'))
    def test_inputs_immutable(self):
        data=fit_prior(['ab'],2,'ab');before=copy.deepcopy(data);p=ExactCharPrior(data);p.score('ab');self.assertEqual(data,before)
    def test_invalid_order(self):
        with self.assertRaises(ValueError):fit_prior(['a'],1)
    def test_invalid_unknown_flag(self):
        l=build_lattice(['u'],{});l['any_reachable_unknown']=False
        with self.assertRaises(ValueError):rank_literal_lattice(l,lm())
    def test_stop_checkpoints_whole_model_rows(self):
        l=build_lattice(['a'],{'a':[v('A')]});rows=[dict(row_index=i,parent_pair=dict(pair_index=i),source_projected_summary=dict(projected_uniqueness='SINGLETON'),lattice=l) for i in range(2)];checks=iter([False,True]);r=list(rank_source_rows(rows,{'U0':lm(order=0),'M2':lm()},lambda:next(checks)));self.assertEqual(len(r),1);self.assertEqual(set(r[0]['prior_predictions']),{'U0','M2'})
if __name__=='__main__':unittest.main()
