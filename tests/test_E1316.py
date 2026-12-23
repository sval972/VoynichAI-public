import math
import unittest
from itertools import product

from tools import E1316 as study


class ConditionalSpellingTests(unittest.TestCase):
    def test_joint_conditionals_sum_to_one_for_both_models(self):
        for f in (study.cohort.fold_score, study.oracle.fold_score):
            normalizers = {'group': 0., 'cohort': 0.}
            for x, y in product((0, 1), repeat=2):
                rows = []
                for word, observed_shape in ((x, 0), (y, 1)):
                    a, b = ([.15, .25], [.45, .25]) if observed_shape == 0 else ([.1, .5], [.1, .2])
                    rows.append(dict(observed_words=1, common_count_log_probability=0.,
                                     spelling=dict(A=math.log(a[word]), B=math.log(b[word])),
                                     lengths=dict(A=math.log(sum(a)), B=math.log(sum(b)))))
                full, shape = (f([dict(r, class_log_sums=r[k]) for r in rows], '1/3')
                               for k in ('spelling', 'lengths'))
                for law in normalizers:
                    normalizers[law] += math.exp(full[law+'_log_probability']-shape[law+'_log_probability'])
            for probability in normalizers.values():
                self.assertAlmostEqual(probability, 1.)

    def test_same_profile_and_single_group_give_zero_contrast(self):
        groups = [dict(group=str(i), fold=i, observed_words=2, lines=1,
                       spelling=dict(A=-8., B=-7.), lengths=dict(A=-3., B=-1.)) for i in range(5)]
        priors = {str(i): '1/3' for i in range(5)}
        for audit in (False, True):
            self.assertAlmostEqual(study.contrasts(groups, priors, audit)['conditional'], 0.)
            groups2 = [dict(g, group=g['group']+str(j), spelling=dict(A=-8., B=-8.),
                            lengths=dict(A=-3., B=-3.)) for g in groups for j in range(3)]
            self.assertAlmostEqual(study.contrasts(groups2, priors, audit)['conditional'], 0.)

    def test_paired_bootstrap_and_source_pair_refusal(self):
        groups = [dict(group=f'{f}.{j}', fold=f, observed_words=2, lines=10,
                       spelling=dict(A=-6.-j, B=-9.+j), lengths=dict(A=-2., B=-2.5))
                  for f in range(5) for j in range(3)]
        priors = {str(i): '1/3' for i in range(5)}
        a, b = [study.summarize(groups, priors, 1, audit) for audit in (False, True)]
        study.io.near(a, b, 'paired samples')
        self.assertEqual(len(a['draws']), 2000)
        self.assertFalse(study.PAIR.fullmatch('results/E1111/v1/ZL_EVA/occurrences.jsonl.gz'))
        ident = dict(source_index=1, locus='x', page='f1r', group='f1', fold=0)
        spell = dict(ident, K=3, observed_glyphs=5, firstword_spelling_or_length_input=False,
                     component_log_probabilities={'FULL_PROFILE': dict(A=-7., B=-8.)})
        path = 'results/E1150/v1/ZL_EVA/fold0/prediction_1.json.gz'
        shape = dict(ident, K=3, lengths=[2, 3], observed_words=2, analysis_role='train',
                     actual_glyphs_or_firstword_supplied=False, source_path=path, source_sha256='a',
                     component_log_probabilities=dict(A=-2., B=-3.))
        split = {'f1': dict(split='train', pages=['f1r'])}
        self.assertEqual(study.check_pair(spell, shape, path, 'a', split, {'0': []})[0], 2)
        for changed in (dict(shape, source_sha256='b'), dict(shape, lengths=[3, 3]),
                        dict(shape, component_log_probabilities=dict(A=-9., B=-3.))):
            with self.assertRaises(AssertionError):
                study.check_pair(spell, changed, path, 'a', split, {'0': []})
        with self.assertRaises(AssertionError):
            study.check_pair(spell, shape, path, 'a', split, {'0': ['f1']})


if __name__ == '__main__':
    unittest.main()
