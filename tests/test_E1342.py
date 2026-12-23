import unittest
from unittest.mock import patch

from tools import E1342 as study


def fixture(index, line):
    return dict(source_index=index, locus=f"owned-{index}", page=f"p{index % 25}",
                group=f"owned-{index % 25}", fold=index % 5, line=line)


class SecondGlyphCarryTests(unittest.TestCase):
    def test_frozen_projection_and_missing_target(self):
        lines = [fixture(0, "y ol qochey ch dy")]
        first, excluded = study.prepare(lines, False)
        study.base.near((first, excluded), study.prepare(lines, True))
        self.assertEqual([r["word_index"] for r in first], [2, 4])
        self.assertEqual(first[0]["context"], ["q", 1, 2, 3, False])
        self.assertEqual((first[0]["near"], first[0]["far"], first[0]["target"]), (False, True, "o"))
        self.assertEqual(excluded["excluded_targets"][0]["reason"], "NO_SECOND_GLYPH")
        segment = study.base.segment
        with patch.object(study.base, "segment", side_effect=lambda word, audit: tuple(segment(word, audit))):
            study.base.near((first, excluded), study.prepare(lines, True))

    def test_owned_end_to_end_scores_and_overlap(self):
        variants = ["y a qo", "a y qe", "a a qo", "y y qe"]
        rows = [fixture(i, variants[i % 4]) for i in range(1000)]
        def run(audit):
            return study.run(audit, lambda _: rows, lambda: None)
        direct, audit = run(False), run(True)
        study.base.near(direct, audit)
        self.assertEqual(direct["outcome"], "IMMEDIATE_SECOND_GLYPH_GAIN")
        for view in study.base.VIEWS:
            block = direct["results"][view]
            self.assertEqual(len(block["ledger"]), 1000)
            self.assertEqual(len(block["scored"]), 1000)
            self.assertEqual(block["support"]["varying"], 500)

    def test_insufficient_overlap_stops_scoring(self):
        result = study.run(False, lambda _: [fixture(0, "a y qe")], lambda: None)
        self.assertEqual(result["outcome"], "UNASSESSABLE_CARRY_SUPPORT")
        self.assertTrue(all("scored" not in r for r in result["results"].values()))

    def test_interval_equivalence_requires_both_cues_and_both_views(self):
        equivalent = dict(mean=0., low=-.005, high=.009)
        d = {v: {"near_edge": equivalent, "far_edge": equivalent, "near_far": equivalent}
             for v in study.base.VIEWS}
        self.assertEqual(study.decision(d), "SECOND_GLYPH_GAIN_WITHIN_MARGIN")
        d[study.base.VIEWS[0]]["far_edge"] = dict(mean=.005, low=-.01, high=.011)
        self.assertEqual(study.decision(d), "UNRESOLVED")
