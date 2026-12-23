import unittest
from unittest.mock import patch

from tools import E1344 as study


def row(i, text):
    return dict(source_index=i, locus=f"owned-{i}", page=f"p{i%25}",
                group=f"owned-{i%25}", fold=i%5, line=text)


class TransferTests(unittest.TestCase):
    def test_roles_use_same_target_and_no_singleton(self):
        frame = [row(0, "y a chdy")]
        a, excluded = study.prepare(frame, False)
        segment = study.base.segment
        with patch.object(study.base, "segment", side_effect=lambda w, audit: tuple(segment(w, audit))):
            b, _ = study.prepare(frame, True)
        self.assertEqual(a, b)
        self.assertEqual([r[2:] for r in a], [
            ("space", (3, True), "a", "ch"),
            ("inside", (3, True), "ch", "d"),
        ])
        self.assertEqual(excluded["singleton_targets"][0]["word_index"], 1)

    def test_normalization_matched_counts_and_fold_exclusion(self):
        variants = ["y ao", "a ye", "y ay", "a yo"]
        rows, _ = study.prepare([row(i, variants[i%4]) for i in range(120)], False)
        direct, audit = [study.tables(rows, 0, a) for a in (False, True)]
        self.assertEqual(direct, audit)
        self.assertEqual({n for n, _ in direct.values()}, {48})
        for _, vectors in direct.values():
            self.assertTrue(all(sum(v) == 1 and min(v) > 0 for v in vectors.values()))
        self.assertEqual(direct, study.tables([r for r in rows if r[0]["fold"] != 0], 0, False))

    def test_owned_end_to_end_and_support_stop(self):
        variants = ["y ao", "a ye", "y ay", "a yo"]
        frame = [row(i, variants[i%4]) for i in range(320)]
        def execute(audit, frame):
            return study.run(audit, lambda _: frame, lambda: None)
        result = execute(False, frame)
        study.base.near(result, execute(True, frame))
        for d in result["results"].values():
            self.assertEqual(len(d["ledger"]), 640)
            self.assertEqual(len(d["scored"]), 640)
            self.assertEqual(len(d["contrasts"]), 2)
        self.assertEqual(execute(False, frame[:60])["outcome"], "UNASSESSABLE_TRANSITION_OVERLAP")

    def test_directional_results_cannot_rescue_joint_decision(self):
        up = dict(mean=.03, low=.01, high=.06)
        equal = dict(mean=0, low=-.01, high=.01)
        entry = dict(own_transfer=up, own_marginal=up, transfer_marginal=up)
        pair = dict.fromkeys(study.ROLES, entry)
        summaries = dict.fromkeys(study.base.VIEWS, pair)
        self.assertEqual(study.decision(summaries), "ROLE_SPECIFIC_ASSOCIATIONS_PREFERRED")
        for role in study.ROLES:
            pair[role] = dict(entry, own_transfer=equal)
        self.assertEqual(study.decision(summaries), "TRANSFERABLE_ASSOCIATIONS_WITHIN_MARGIN")
        pair["inside"] = dict(entry, transfer_marginal=equal)
        self.assertEqual(study.decision(summaries), "UNRESOLVED")
