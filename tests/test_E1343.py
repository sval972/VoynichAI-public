from fractions import Fraction
from math import exp, fsum
import unittest
from unittest.mock import patch

from tools import E1343 as study


def row(i, words):
    return dict(source_index=i, locus=f"owned-{i}", page=f"p{i%25}",
                group=f"owned-{i%25}", fold=i%5, line=words)


class ContextReuseTests(unittest.TestCase):
    def test_prefix_only_excludes_first_word_and_wrong_shape(self):
        frame = [row(0, "qo y qo a qe y qo qok qok")]
        result, _, primary = study.assess(frame, False, lambda: None)
        second, _, _ = study.assess(frame, True, lambda: None)
        study.base.near(result, second)
        self.assertEqual(result["ledger"][1]["pool_size"], 0)
        item = primary[0][0]
        self.assertEqual(item["word_index"], 6)
        self.assertEqual(item["totals"], [2, 3, 3])
        self.assertEqual(item["hits"], [1, 2, 1])
        seg = study.base.segment
        with patch.object(study.base, "segment", side_effect=lambda word, audit: tuple(seg(word, audit))):
            tuple_result, _, _ = study.assess(frame, True, lambda: None)
        study.base.near(result, tuple_result)

    def test_allocation_normalizes_and_keeps_duplicate_occurrences(self):
        a, b = tuple("qo"), tuple("qe")
        donors = [(a, False), (a, True), (b, False)]
        p, s, o = study.donor_counts(donors, False, False)
        self.assertEqual((p, s, o), study.donor_counts(donors, False, True))
        self.assertEqual((p[a], s[a], o[a]), (2, 3, 3))
        for model in (p, s, o):
            self.assertEqual(sum(Fraction(v, sum(model.values())) for v in model.values()), 1)
        frame, _ = study.prepare([row(0, "y qo a qe"), row(1, "y qk a qe")], False)
        model = study.train(frame, False)[0]
        self.assertEqual(model, study.train(frame, True)[0])
        self.assertEqual(model[0][(("q", True, 2, True, True), "o")], 0)
        self.assertAlmostEqual(fsum(exp(study.word_log(("q", g), True, model, True))
                                     for g in study.ALPHABET), 1)

    def test_owned_scoring_and_joint_gate(self):
        frames = [row(i, "y qo a qe y qo") for i in range(200)]
        def execute(audit, rows):
            return study.run(audit, lambda _: rows, lambda: None)
        a, b = (execute(audit, frames) for audit in (False, True))
        study.base.near(a, b)
        for d in a["results"].values():
            self.assertEqual((d["support"]["targets"], len(d["scored"])), (1000, 200))
        insufficient = execute(False, frames[:20])
        self.assertEqual(insufficient["outcome"], "UNASSESSABLE_DONOR_CONTEXT")
        self.assertFalse(insufficient["summaries"])

    def test_decisions_have_symmetric_advantage_requirements(self):
        pos = dict(mean=.007, low=.001, high=.013)
        neg = dict(mean=-.007, low=-.013, high=-.001)
        eq = dict(mean=.001, low=-.003, high=.004)
        for row_, expected in [
            (dict(same_pool=pos, same_opposite=pos, opposite_pool=neg), "SAME_CONTEXT_DONOR_ADVANTAGE"),
            (dict(same_pool=neg, same_opposite=neg, opposite_pool=pos), "OPPOSITE_CONTEXT_DONOR_ADVANTAGE"),
            (dict(same_pool=eq, same_opposite=eq, opposite_pool=eq), "SAME_CONTEXT_GAIN_WITHIN_MARGIN"),
        ]:
            self.assertEqual(study.decision(dict.fromkeys(study.base.VIEWS, row_)), expected)
