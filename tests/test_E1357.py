from fractions import Fraction
import json
import unittest

from tools import E1357 as study


class WordCountAtLengthTests(unittest.TestCase):
    def test_counting_preserves_first_word_and_nonspace_length(self):
        a,b = study.table(),study.table()
        for target,audit in ((a,False),(b,True)):
            study.add(target,"g","aaa b cc",audit)
            study.add(target,"g","a b c d ee",audit)
        self.assertEqual(a,b)
        self.assertEqual(study.encode_bins(a),{"g":{"6":[2,8]}})
        self.assertEqual(study.encode_bins(a),json.loads(json.dumps(study.encode_bins(a))))

    def test_exact_remainder_and_separate_length_effect(self):
        observed = {9:[1,3],12:[1,4],16:[1,5]}
        model = {9:[18,72],12:[1,4],16:[39,234],19:[59,413]}
        a,b = [study.decomposition(observed,model,audit) for audit in (False,True)]
        self.assertEqual(a,b)
        self.assertEqual((a["matched_lines"],a["matched_generated"],a["cells"]),(2,57,2))
        self.assertEqual(Fraction(a["conditional"]),1)
        terms = [Fraction(a[k]) for k in ("fixed_length","length_distribution","nonoverlap")]
        self.assertEqual(sum(terms),Fraction(a["raw"]))
        self.assertNotEqual(terms[1],0)
        self.assertNotEqual(terms[2],0)

    def test_frozen_fixture_matches_forty_groups_on_both_models(self):
        obs = {9:[2,6],12:[2,8]}
        pred = {9:[78,312],12:[78,312]}
        counts = [study.decomposition(obs,pred,audit) for audit in (False,True)]
        self.assertEqual(counts[0],counts[1])
        self.assertEqual(Fraction(counts[0]["conditional"]),Fraction(1,2))
        for seed in (4,9):
            groups = [dict(group=str(i),glyphs=1,gain_bits=float(Fraction(counts[0]["conditional"]))) for i in range(40)]
            prod = study.base.bootstrap(groups,seed)
            audit = study.base.reference_bootstrap(groups,seed)
            study.base.near(prod,audit)

    def test_model_claims_require_both_readings(self):
        high = dict(mean=.2,low=.05,high=.4)
        zero = dict(mean=0,low=-.05,high=.05)
        models = dict(zip(study.MODELS,(high,zero),strict=True))
        summary = dict.fromkeys(study.VIEWS,models)
        out = study.decide(summary)
        self.assertEqual(list(out.values()),["CONDITIONAL_WORD_COUNT_EXCESS","MATCHED_LENGTH_WITHIN_ZERO_MARGIN"])
        summary[study.VIEWS[0]] = dict.fromkeys(study.MODELS,zero)
        self.assertEqual(study.decide(summary)[study.MODELS[0]],"UNRESOLVED")
