from fractions import Fraction
import unittest

from tools import E1345 as study


class HistoricalTransferTests(unittest.TestCase):
    def test_literal_codepoint_roles_and_tuple_input(self):
        rows = [dict(index=5, group="owned", fold=0, words=("zy", "a", "kö"))]
        a = list(study.events(rows, False))
        self.assertEqual(a, list(study.events(rows, True)))
        self.assertEqual([x[2:6] for x in a], [
            ("space", (2, True), "a", "k"),
            ("inside", (2, True), "k", "ö"),
        ])

    def test_equal_count_fit_normalizes_and_excludes_target_fold(self):
        chars = "abcdefghijklmnopqrstuvwxyz"
        rows = [dict(index=i, group=str(i%30), fold=i%5,
                     words=["xy"+chars[i%26], chars[i%26]+"ca", "ab"])
                for i in range(1500)]
        records = list(study.events(rows, False))
        ranks, table = study.fit(records, 0, False)
        self.assertEqual(len(ranks), 18)
        self.assertTrue(table)
        self.assertEqual((ranks, table), study.fit(records, 0, True))
        self.assertEqual((ranks, table), study.fit([r for r in records if r[1]], 0, False))
        for marginal, transfer in table.values():
            self.assertEqual(len(marginal), 19)
            self.assertIn(study.OTHER, marginal)
            self.assertEqual((sum(marginal.values()),sum(transfer.values())), (1,1))

    def test_common_support_and_equal_cells(self):
        rows = [(str(i%20), Fraction(1,4), Fraction(1,2)) for i in range(50)]
        c = {(2,True,0):rows, (3,True,0):rows, (3,False,0):rows}
        cells = {(v,r):c for v in study.VIEWS for r in study.ROLES}
        totals = {v:dict.fromkeys(study.ROLES,150) for v in study.VIEWS}
        keys, support = study.support(cells,totals)
        self.assertEqual(len(keys),3)
        self.assertTrue(all(x["passes"] for x in support.values()))
        groups = study.aggregate(c,keys)
        sampled = study.previous.paired({"a":groups,"b":groups},13,True)
        self.assertAlmostEqual(sampled["summaries"]["a"]["mean"],1)
        cells[study.VIEWS[0],study.ROLES[0]] = {}
        self.assertFalse(any(x["passes"] for x in study.support(cells,totals)[1].values()))

    def test_historical_decision_requires_native_pattern(self):
        down = dict(mean=-.04, low=-.07, high=-.01)
        up = dict(mean=.04, low=.01, high=.07)
        zero = dict(mean=0, low=-.01, high=.01)
        d = {v:dict(space=down,inside=up) for v in study.VIEWS}
        self.assertEqual(study.decide(d), "DIRECTIONAL_PATTERN_IN_KNOWN_WRITING")
        for v in study.historical.FORMS:
            d[v] = dict(space=zero,inside=zero)
        self.assertEqual(study.decide(d), "HISTORICAL_TRANSFER_WITHIN_ZERO_MARGIN")
        d[study.reuse.VIEWS[0]]["inside"] = zero
        self.assertEqual(study.decide(d), "NATIVE_DIRECTIONAL_GATE_MISSED")
