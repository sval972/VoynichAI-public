import hashlib
from itertools import permutations, product
import json
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

from tools import alcherio_order_opportunity as recipes
from tools import folio_margin_candidates as marks
from tools import folio_margin_image_survey as photos


class MarginOpportunityTests(unittest.TestCase):
    def test_roster_matches_receipts_and_excludes_mixed_canvases(self):
        rows = photos.roster()
        receipts = json.loads(photos.RECORD.read_bytes())["rows"]
        self.assertEqual(
            rows, [{k: v for k, v in r.items() if k != "sha256"} for r in receipts]
        )
        self.assertEqual(len(rows), 148)
        for row in rows:
            self.assertFalse(
                any(
                    s in row["label"]
                    for s in (
                        "99r",
                        "99v",
                        "69v and 70r",
                        "88v and 89r",
                        "89v and 90r",
                        "94v and 95r",
                    )
                )
            )
            x, y, w, h = row["region"]
            width, height = row["canvas"]
            self.assertTrue(0 < x < x + w < width and 0 < y < y + h < height)

    def test_blank_supplies_no_candidates(self):
        for exterior in (False, True):
            with patch.object(
                marks.Image, "open", return_value=Image.new("L", (110, 220), 245)
            ):
                self.assertEqual(
                    marks.candidates({"id": "blank"}, exterior=exterior), (0, 0, [])
                )

    def test_local_image_checksums(self):
        records = json.loads(photos.RECORD.read_bytes())["rows"]
        if not all((photos.WORK / (r["id"] + ".jpg")).exists() for r in records):
            self.skipTest("Local image derivatives absent")
        for r in records:
            self.assertEqual(
                hashlib.sha256(
                    (photos.WORK / (r["id"] + ".jpg")).read_bytes()
                ).hexdigest(),
                r["sha256"],
            )


class SourceOrderTests(unittest.TestCase):
    def test_graph_ignores_headers_and_frequent_words(self):
        docs = [["h"] * 8 + ["a", str(i), "common"] for i in range(9)]
        docs[0].append("pair")
        docs[1].append("pair")
        graph = recipes.shared_graph(docs, [99] * 9)
        self.assertEqual(graph.sum(), 4)
        np.testing.assert_array_equal(graph[:2, :2], np.ones((2, 2)))

    @unittest.skipUnless(recipes.XML.exists(), "Local known-answer XML absent")
    def test_joint_order_by_direct_enumeration(self):
        # Separate construction: enumerate every full order and sum upper-triangle
        # coordinates directly. Never factor the joint distribution by blocks.
        pages = recipes.ET.parse(recipes.XML).findall(".//OBJECT")
        english, latin = (recipes.read_recipes(pages, p) for p in (0, 1))
        blocks = [tuple(i - 1 for i in group) for group in recipes.BLOCKS]

        def graph(docs, limits):
            vocabulary = [set(row[8:n]) for row, n in zip(docs, limits)]
            counts = recipes.Counter(w for vs in vocabulary for w in vs)
            kept = [{w for w in vs if 2 <= counts[w] <= 6} for vs in vocabulary]
            return np.array(
                [
                    [len(a & b) / max(1, (len(a) * len(b)) ** 0.5) for b in kept]
                    for a in kept
                ]
            )

        latin_graph = graph(latin, [10000] * 20)
        english_graph = graph(english, recipes.slot_counts())
        ii, jj = np.array(
            [
                (i, j)
                for i in range(20)
                for j in range(i + 1, 20)
                if all(i not in block or j not in block for block in blocks)
            ]
        ).T
        weights = english_graph[ii, jj]
        true = (weights * latin_graph[ii, jj]).sum()
        right = np.array(list(permutations(blocks[2])))
        total = tail = 0
        for p, q in product(permutations(blocks[0]), permutations(blocks[1])):
            orders = np.tile(np.arange(20), (len(right), 1))
            orders[:, blocks[0]] = p
            orders[:, blocks[1]] = q
            orders[:, blocks[2]] = right
            scores = (latin_graph[orders[:, ii], orders[:, jj]] * weights).sum(axis=1)
            tail += np.count_nonzero(scores >= true - 1e-9)
            total += len(right)
        actual = recipes.normalized_check(latin, english, recipes.slot_counts())
        self.assertEqual((tail, total), (131950, 518400))
        self.assertEqual((tail, total), (actual["at_least_correct"], actual["total"]))


if __name__ == "__main__":
    unittest.main()
