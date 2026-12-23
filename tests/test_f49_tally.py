import json
import unittest

from tools.f49_tally import OUT, models
from tools.f49_tally_audit import audit, raw_band
from tools.f49_tally_score import rotations, score
from tools.f49_phase_hull import hull_periods
from tools.f49_tally_grade import omitted_phases
from itertools import product
from random import Random


class TallyTests(unittest.TestCase):
    def test_registered_control_and_exact_rotations(self):
        fixture = json.loads((OUT/"controls_r02.json").read_bytes())
        orders = list(rotations())
        self.assertEqual(len(set(map(tuple,orders))),156)
        self.assertEqual(orders[0],list(range(20)))
        for name,bands in fixture["bands"].items():
            observed = score(fixture["tags"],bands)
            self.assertEqual(audit(fixture["tags"],bands),observed)
            self.assertEqual(json.loads(json.dumps(observed)),fixture["decisions"][name])

    def test_injective_map_and_unknowns(self):
        self.assertEqual(models(["x","y","x"],[3,3]),{2:{"x":0,"y":1},6:{"x":0,"y":3}})
        self.assertEqual(models(["x",None,"x"],[2,3]),{1:{"x":0},5:{"x":0}})

    def test_raw_optional_boundaries_and_unsupported_syntax(self):
        self.assertEqual(raw_band("<f49v.2,+P0> <%>aa.b<->c,d<$>",2),(2,4))
        for raw in ("ab..cd","ab<unhandled>cd","ab[c:d,e]","a{b.c}",""):
            with self.assertRaises(ValueError):
                raw_band("<f49v.2,+P0> "+raw,2)

    def test_hull_against_exhaustive_integer_assignments(self):
        rng = Random(236502)
        labels = ["a",None,"b","c","a","b"]
        for _ in range(100):
            lo = [rng.randint(1,5) for _ in range(5)]
            bands = [(n,n+rng.randrange(3)) for n in lo]
            expected = set()
            for steps in product(*(range(a,b+1) for a,b in bands)):
                expected.update(models(labels,steps))
            self.assertEqual(hull_periods(labels,bands),sorted(expected))

    def test_split_readers_and_omitted_phases(self):
        fixture = json.loads((OUT/"controls_r02.json").read_bytes())
        split = fixture["decisions"]["witness_split"]
        self.assertEqual((split["common_possible"],split["hull_possible"],split["verdict"]),([], [40], "inconclusive"))
        tags = fixture["tags"]
        bands = fixture["bands"]["positive"]
        fit = score(tags,bands)
        result = omitted_phases(tags,bands,fit["shared_maximal"],{w:["unknown"]*21 for w in bands})
        self.assertEqual(len(result),12)
        self.assertTrue(all(r["coincident_retained_tag"]=="C" for r in result if r["margin_locus"]==21))
