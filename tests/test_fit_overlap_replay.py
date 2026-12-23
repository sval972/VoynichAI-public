import copy
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from replay_fit_overlap import actual_absences, compact, fit_loss, fixed_lists, load_canonical, min_assignment


class FitOverlapReplay(unittest.TestCase):
    def test_fit_cost_without_held_labels(self):
        matrix = [[(i * j + 2 * i - j) % 11 for j in range(6)] for i in range(6)]
        oracle = min(sum(row[j] for row, j in zip(matrix, assignment)) for assignment in permutations(range(6)))
        self.assertEqual(min_assignment(matrix), oracle)
        left = [[str(i)] for i in range(11)]
        right = [[str(10 - i) + "x"] for i in range(11)]
        mapping = {str(i): str(i) + "x" for i in range(11)}
        self.assertEqual(fit_loss(left, right, mapping), 0)
        self.assertEqual(fit_loss(left, right, {}), 1)

    def test_true_absences_survive_wrong_family_or_no_admission(self):
        answers = {f"query{i}": {"relative": [] if i in (2, 4) else [f"relative{i}"]} for i in range(7)}
        wrong = {k: f"foil-{k}" for k in answers}
        wrong["query4"] = None
        self.assertEqual(actual_absences(answers, wrong), {"wrong": 1, "abstain": 1})
        self.assertEqual(actual_absences(answers, None), {"wrong": 0, "abstain": 2})
        del wrong["query2"]
        with self.assertRaises(ValueError):
            actual_absences(answers, wrong)

    def test_fixed_held_and_foil_bytes(self):
        roles = {k: k + "-id" for k in ("query", "copy", "relative", "broken", "foil1", "foil2")}
        words = {"fit": {str(i): [f"fit-{i}"] for i in range(11)}, "held": {str(i): [f"held-{i}"] for i in range(7)}}
        original = {"query": roles["query"], "lists": {v: copy.deepcopy(words) for v in roles.values()}}
        self.assertEqual(load_canonical(compact(original) + b"\n"), original)
        with self.assertRaises(ValueError):
            load_canonical(compact(original))
        new = copy.deepcopy(original)
        new["lists"][roles["relative"]]["fit"]["0"] = ["different"]
        fixed_lists(original, new, roles, identical=False)
        with self.assertRaises(ValueError):
            fixed_lists(original, new, roles, identical=True)
        new["lists"][roles["relative"]]["held"]["1"] = ["held-0"]
        with self.assertRaises(ValueError):
            fixed_lists(original, new, roles, identical=False)
        new = copy.deepcopy(original)
        new["lists"][roles["foil1"]]["fit"]["2"] = ["changed-foil"]
        with self.assertRaises(ValueError):
            fixed_lists(original, new, roles, identical=False)


if __name__ == "__main__":
    unittest.main()
