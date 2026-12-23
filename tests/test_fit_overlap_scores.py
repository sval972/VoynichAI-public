"""Integrity checks for paired inputs, using only artificial words."""
import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from fit_overlap_scores import geometry, invariants, check_pair, fit_only_loss


class OverlapInputs(unittest.TestCase):
    def test_coverage_counts_repetitions(self):
        x=geometry({"fit":{"a":["x","y"]},"held":{"b":["x","x","y","z","z"]}})
        self.assertEqual((3,2),(x["held_signs_covered"],x["held_types_covered"]))

    def test_preserve_held_rank_and_foil_fits(self):
        roles={k:k for k in ("query","relative","copy","broken","foil1","foil2")}
        parts={"held":{"h1":["a"],"h2":["a","b"]},"fit":{str(i):["a","b"] for i in range(11)}}
        p={"query":"query","lists":{l:copy.deepcopy(parts) for l in roles}}
        q=copy.deepcopy(p)
        q["lists"]["relative"]["fit"]["new"]=q["lists"]["relative"]["fit"].pop("0")
        invariants(p,q,roles)
        check_pair(p,q,"relative","query")
        q["lists"]["foil1"]["fit"]["other"]=q["lists"]["foil1"]["fit"].pop("0")
        with self.assertRaises(ValueError):invariants(p,q,roles)
        with self.assertRaises(ValueError):check_pair(p,q,"relative","query")
        q=copy.deepcopy(p)
        q["lists"]["query"]["held"]=dict(reversed(list(parts["held"].items())))
        with self.assertRaises(ValueError):invariants(p,q,roles)

    def test_diagnostic_takes_no_held_words(self):
        query={"fit":{"a":["0"],"b":["0","1"]}}
        candidate={"fit":{"q":["3","2"],"p":["3"]}}
        self.assertEqual(0,fit_only_loss(query,candidate))
