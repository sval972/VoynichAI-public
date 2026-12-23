import itertools
from math import fsum
import unittest

from tools import E1341 as study


class BoundaryExchangeTests(unittest.TestCase):
    def test_simultaneous_exchange_length_and_inventory(self):
        words = ["abc", "def", "ghi", "jk", "lmn", "opq"]
        expected = ["abd", "ceg", "fhi", "jk", "lmo", "npq"]
        for audit in (False, True):
            self.assertEqual(study.exchange(words, audit), (expected, 3, 3))
            self.assertEqual(study.exchange(expected, audit), (words, 3, 3))
        self.assertEqual(sorted("".join(expected)), sorted("".join(words)))
        self.assertEqual(list(map(len, words)), list(map(len, expected)))

    def test_complete_binary_support_bijection_and_role_rows(self):
        alphabet = "ab"
        shapes = (3, 3, 2)
        samples = set()
        for glyphs in itertools.product(alphabet, repeat=sum(shapes)):
            chars = "".join(glyphs)
            words = [chars[:3], chars[3:6], chars[6:]]
            samples.add(tuple(study.exchange(words, False)[0]))
        self.assertEqual(len(samples), 2**sum(shapes))
        self.assertEqual([e[0] for e in study.events(["ab", "aaab"])],
                         ["start", (True, True), "start", (True, False),
                          (False, False), (False, True)])

    def test_relabeling_score_antisymmetry_and_audit(self):
        rows = [dict(words=["abcd", "cfed", "abcc", "ctt"], fold=f, group=str(f)) for f in range(5)]
        rows += [dict(words=[], fold=0, group="0"), dict(words=["z"], fold=0, group="0")]
        native = study.score(rows, False, lambda: None)
        study.base.near(native, study.score(rows, True, lambda: None))
        swapped = [dict(r, words=study.exchange(r["words"], False)[0]) for r in rows]
        other = study.score(swapped, True, lambda: None)
        self.assertAlmostEqual(fsum(r["gain_bits"] for r in native.values()),
                               -fsum(r["gain_bits"] for r in other.values()))
        self.assertEqual(native["0"]["lines"], 3)
        a = study.summarize(dict.fromkeys(study.reuse.VIEWS, native), 1341000, False)
        b = study.summarize(dict.fromkeys(study.reuse.VIEWS, native), 1341000, True)
        study.base.near(a, b)
        self.assertEqual(a[study.reuse.VIEWS[0]], a[study.reuse.VIEWS[1]])

    def test_calibration_precedes_native_verdict(self):
        negative = dict(mean=-.03, high=-.01, low=-.05)
        positive = dict(mean=.03, high=.05, low=.01)
        data = dict.fromkeys(study.VIEWS, negative)
        self.assertEqual(study.decide(data), "DIRECT_SPELLING_PREFERRED")
        data.update(dict.fromkeys(study.reuse.VIEWS, positive))
        self.assertEqual(study.decide(data), "BOUNDARY_EXCHANGE_PREFERRED")
        data[study.historical.FORMS[0]] = positive
        self.assertEqual(study.decide(data), "HISTORICAL_ORIENTATION_GATE_MISSED")
