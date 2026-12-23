"""Checks on the historical pilot's observable and refusal rule."""
import unittest

from tools.seabor_calibration import grade, predict, shuffled


class AnonymousPilot(unittest.TestCase):
    def test_disjoint_alphabets_permuted_words_and_exact_tie(self):
        lists, lengths = {}, {}
        for name in ("left", "right", "decoy"):
            lists[name] = {}
            for phase in ("fit", "dev", "held"):
                # Two different words may expose the same three signs.
                words = {name + phase + str(i): [name + "x", name + "y", name + "z"]
                         for i in (0, 1)}
                lists[name][phase] = words
                lengths.update({h: 3 for h in words})
                self.assertEqual(words, shuffled(words))
        payload = {"P": {"query": "left", "lists": lists}}
        actual = predict(payload, {"P": lengths})
        for method in actual["P"].values():
            for phases in method.values():
                for cell in phases.values():
                    self.assertEqual(0, cell["loss"])
                    self.assertEqual({None}, set(cell["choices"].values()))
        all_handles = {h: str(i) for i,h in enumerate(lengths)}
        key = {"P": {"positive": "right", "family": "mock", "sets": all_handles,
                     "languages": {n:n for n in lists}, "held_candidate_handles": lists["right"]["held"]}}
        # An exact tie or a loss equal to the cutoff never wins.
        for method in grade(actual, key).values():
            out = method["panels"]["mock"]
            self.assertEqual("abstain", out["present"])
            self.assertEqual("abstain", out["absent"])

    def test_shuffle_preserves_each_position(self):
        words = {str(i): [3*i, 3*i+1, 3*i+2] for i in range(16)}
        alternative = shuffled(words)
        self.assertNotEqual(words, alternative)
        for i in range(3):
            self.assertEqual(sorted(w[i] for w in words.values()),
                             sorted(w[i] for w in alternative.values()))
