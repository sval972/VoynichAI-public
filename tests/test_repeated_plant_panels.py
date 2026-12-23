import itertools
import unittest

from tools.repeated_plant_panels import PICTURED, assignments, grade, historical_groups


class PlantPanelTests(unittest.TestCase):
    def test_unique_and_uninformative_assignments(self):
        layouts = list(assignments())
        self.assertEqual(len(set(layouts)), 35)
        self.assertEqual(sum(x[2] == 2 for x in layouts), 7)
        donors = [{str(i)} for i in range(7)]
        correct = [{str(i) for i, owner in enumerate(PICTURED) if owner == p} for p in range(3)]
        self.assertTrue(grade(donors, correct)["recovered"])
        self.assertEqual(grade(donors, [set()] * 3)["tied_including_pictured"], 35)

    def test_independent_historical_enumeration(self):
        # Enumerate all panel permutations, then count each word's owners directly.
        possible = set(itertools.permutations(PICTURED))
        layouts = [x for x in possible if x[1] == x[3]]
        observed = []
        for book, group in historical_groups():
            donors = [set(r["description_words"][:60]) for r in group]
            for shift in range(7):
                rx = [set() for _ in range(3)]
                for i, p in enumerate(PICTURED):
                    rx[p].update(group[(i + shift) % 7]["remedy_words"][:(42, 21, 84)[p]])
                cells = [[0] * 3 for _ in group]
                for p, words in enumerate(rx):
                    for word in words:
                        owners = [i for i, words_in_chapter in enumerate(donors) if word in words_in_chapter]
                        if 1 <= len(owners) <= 2:
                            for owner in owners:
                                cells[owner][p] += 2 if len(owners) == 1 else 1
                totals = [sum(cells[i][p] for i, p in enumerate(layout)) for layout in layouts]
                score = totals[layouts.index(PICTURED)]
                expected = [sum(row[p] for row, col in zip(cells, PICTURED) if col == p) for p in range(3)]
                actual = grade(donors, rx)
                self.assertEqual(actual["panel_scores"], expected)
                self.assertEqual(actual["stronger"], sum(t > score for t in totals))
                self.assertEqual(actual["tied_including_pictured"], totals.count(score))
                observed.append((book, shift))
        self.assertEqual(len(observed), 70)
