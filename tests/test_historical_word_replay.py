import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from historical_word_challenge import scores
from historical_word_grade import decision, grade
from historical_word_replay import (
    edit_cost, exhaustive, fit_profile, grade_words, projected_cost, replay_decision, replay_grade, replay_scores,
)


def read(path):
    return json.loads(path.read_bytes())


def pilot_key(masked, old):
    key = {}
    for panel, data in masked.items():
        original = old[panel]
        roles, truth = original["roles"], original["words"]
        allowed = {}
        for query in data["lists"][roles["query"]]["held"]:
            allowed[query] = {}
            for role, field in (("relative", 1), ("copy", 0)):
                candidates = data["lists"][roles[role]]["held"]
                allowed[query][role] = [handle for handle in candidates if truth[handle][field] == truth[query][field]]
        key[panel] = {"roles": roles, "answers": allowed, "block": original["query_name"]}
    return key


class HistoricalWordReplay(unittest.TestCase):
    def test_edit_and_baseline_costs(self):
        mapping = {"a": "w", "b": "x", "c": "y"}
        self.assertEqual(edit_cost("abc", "wxy", mapping), 0)
        self.assertEqual(edit_cost("abc", "wqy", mapping), 333333)
        self.assertEqual(edit_cost("ab", "zwx", mapping), 333333)
        self.assertEqual(edit_cost("abc", "wy", mapping), 333333)
        self.assertEqual(edit_cost("q", "q", {}), 1_000_000)
        profile = fit_profile(["abca", "bbba"])
        self.assertEqual(profile["a"][1], (2/6, 1/6, 3/6))
        self.assertEqual(projected_cost("q", "q", profile, profile, "position"), 10**12)
        self.assertEqual(projected_cost("abc", "abc", profile, profile, "length"), 0)
        self.assertEqual(projected_cost("ab", "ab", profile, profile, "frequency"), 0)
        self.assertEqual(projected_cost("a", "abc", profile, profile, "length"), 2 * 10**12)

    def test_global_tie_only_affects_exchanged_words(self):
        matrix = [[int(i != j) for j in range(7)] for i in range(7)]
        matrix[1][0] = matrix[0][1] = 0
        result = exhaustive(matrix, range(7), range(7), 1)
        self.assertEqual(result["loss"], 0)
        self.assertEqual(list(result["choices"].values()), [None, None, 2, 3, 4, 5, 6])
        with self.assertRaises(ValueError):
            exhaustive([], [], [], 1)

    def test_strict_acceptance_word_absence_and_false_admissions(self):
        roles = {role: "opaque_" + role for role in ("query", "copy", "relative", "broken", "foil1", "foil2")}
        words = {i: {"relative": [] if i >= 4 else [i], "copy": [i]} for i in range(7)}
        key = {"test": {"roles": roles, "answers": words, "block": "invented"}}
        # Intentionally reuse numeric handles across role namespaces. A wrong role
        # never receives word credit, even when its handle also exists in a right role.
        choices = {i: i if i != 6 else None for i in range(7)}
        pred = {"test": {
            label: {"full": {"choices": choices, "loss": 0.9}}
            for role, label in roles.items() if role != "query"
        }}
        cut = {"full": 0.5}
        def observed():
            result = replay_grade(pred, key, cut)
            self.assertEqual(result, grade(pred, key, cut))
            return result["test"]["methods"]["full"]

        pred["test"][roles["relative"]]["full"]["loss"] = 0.5
        result = observed()
        self.assertEqual(result["offers"]["genuine"]["list"], "abstain")
        self.assertEqual(result["offers"]["genuine"]["words"]["abstain_on_missing"], 3)
        pred["test"][roles["relative"]]["full"]["loss"] = 0.4
        result = observed()
        self.assertEqual(result["offers"]["genuine"]["list"], "correct")
        self.assertEqual(result["offers"]["genuine"]["words"], {
            "correct": 4, "abstain": 1, "wrong": 2, "missing": 3, "wrong_on_missing": 2, "abstain_on_missing": 1,
        })
        pred["test"][roles["foil1"]]["full"]["loss"] = 0.4
        self.assertEqual(observed()["offers"]["genuine"]["list"], "abstain")
        pred["test"][roles["foil1"]]["full"]["loss"] = 0.3
        for result in observed()["offers"].values():
            self.assertEqual(result["list"], "wrong")
            self.assertEqual(result["words"], {
                "correct": 0, "abstain": 1, "wrong": 6, "missing": 7, "wrong_on_missing": 6, "abstain_on_missing": 1,
            })
        self.assertEqual(replay_grade({}, {}, cut), {})
        with self.assertRaises(ValueError):
            grade_words({}, words, "relative")

    def test_exposed_pilot(self):
        # These are the original, already graded development pilot files only.
        work = ROOT / "tmp/fullform_20261130"
        if not (work / "masked.json").exists() or not (work / "key.json").exists():
            self.skipTest("The local exposed full-form pilot custody files are unavailable")
        publication = ROOT / "results/feasibility/fullform_20261130"
        masked, old = read(work / "masked.json"), read(work / "key.json")
        published, original = read(publication / "predictions.json"), read(publication / "grade.json")
        values = {}
        for phase in ("dev", "held"):
            values[phase] = replay_scores(masked, phase)
            self.assertEqual(values[phase], scores(masked, phase))
            for panel, all_scores in values[phase].items():
                for candidate, score in all_scores.items():
                    self.assertEqual(score["full"], published[panel]["full"][phase][candidate])
        roles = ("broken", "foil1", "foil2")
        limits = {
            m: min(values["dev"][p][k["roles"][role]][m]["loss"] for p, k in old.items() for role in roles)
            for m in ("full", "position", "frequency", "length")
        }
        self.assertEqual(limits, {
            "full": original["full"]["strict_loss_cutoff"], "length": 0.0,
            "position": 0.24796921433628571, "frequency": 0.2142401285437143,
        })
        key = pilot_key(masked, old)
        graded = replay_grade(values["held"], key, limits)
        self.assertEqual(graded, grade(values["held"], key, limits))
        for result in graded.values():
            self.assertEqual(replay_decision(result), decision(result))
            prior = original["full"]["panels"][result["block"]]
            full = result["methods"]["full"]
            for role in ("relative", "copy"):
                for metric in ("correct", "wrong", "abstain"):
                    self.assertEqual(full["conditional"][role][metric], prior[role][metric])
                self.assertEqual(7 - full["conditional"][role]["missing"], prior[role]["available"])
            for offer, label in [("identity", "identical"), ("genuine", "related"), ("unrelated", "absent"), ("broken", "broken")]:
                self.assertEqual(full["offers"][offer]["selected"] or "abstain", prior["choices"][label])


if __name__ == "__main__":
    unittest.main()
