from collections import Counter
import string
import unittest

from tools.gerard_paired_plate_intake import candidates
from tools.numbered_fragment_names import historical_scores


class CaptionControlTests(unittest.TestCase):
    def test_independent_locator_and_word_index(self):
        rows = {r["printed"]: r for r in candidates(include_passages=True) if r["book"] == "2"}
        names = {}
        index = {}
        for p, row in rows.items():
            for token in set(row["description_words"][:44]):
                index.setdefault(token, set()).add(p)
            fig = row["figure"].strip()
            if fig.endswith("."):
                head = fig[:-1].replace(":", ".")
                prefix, dot, last = head.rpartition(".")
                last = last.strip()
                if dot and last and all(c in string.ascii_letters for c in last):
                    names[p] = last.lower()
        results = historical_scores()
        self.assertEqual(len(names), 11)
        self.assertEqual(Counter(r["page"] for r in results), Counter(names.keys()))
        for r in results:
            p = r["page"]
            near = sorted(set(rows) - {p}, key=lambda q: (abs(q - p), q))
            keep = {p, *near[:15]}
            found = keep & index.get(names[p], set())
            self.assertEqual(set(r["matches"]), found)
            self.assertEqual(r["correct"], found == {p})
            self.assertEqual(r["wrong_unique"], len(found) == 1 and p not in found)
            self.assertEqual(r["nearest_wrong"], found == {near[0]})
