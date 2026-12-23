from collections import defaultdict
from fractions import Fraction
from itertools import product
import unittest
from unittest.mock import patch

from tools import E1255 as study


def fixture():
    frame = []
    for i, middle in enumerate('eidklyrtnmsp'):
        word = f'aoa{middle}a'
        for fold in range(2):
            group = f'f{20+2*i+fold}'
            for _ in range(2):
                index = len(frame)
                frame.append(dict(source_index=index, locus=f'{group}r.{index}', page=f'{group}r',
                                  group=group, fold=fold, line=f'o {word} o'))
    return frame


class TestWordTransitionClass(unittest.TestCase):
    def test_all_binary_words_through_eight_glyphs(self):
        buckets = defaultdict(set)
        for length in range(1, 9):
            for word in product('ab', repeat=length):
                buckets[study.signature(word)].add(word)
        for key, words in buckets.items():
            a = study.spellings(key, False)
            b = study.spellings(key, True)
            self.assertEqual(a, b)
            self.assertEqual(set(a[1]), words)

    def test_distinct_orbits_and_cap(self):
        key = study.signature(tuple('abaca'))
        bounds, words = study.spellings(key, True)
        self.assertEqual(bounds, [2, 2])
        self.assertEqual(words, [tuple('abaca'), tuple('acaba')])
        with patch.object(study, 'ORDER_CAP', 1):
            self.assertEqual(study.spellings(key, False), ([2, 2], []))
            self.assertEqual(study.spellings(key, True), ([2, 2], []))

    def test_vocab_excludes_whole_target_fold(self):
        form = tuple('abaca')
        rows = [dict(word=form, fold=fold) for fold in (0, 0, 1, 2)]
        a, b = (study.vocabulary(rows, audit) for audit in (False, True))
        self.assertEqual(a, b)
        self.assertEqual([v[form] for v in a], [2, 3, 3, 4, 4])

    def test_normalized_attestation_rivals(self):
        for size in range(2, 9):
            for hits in range(size+1):
                values = [study.metrics(i < hits, size, hits) for i in range(size)]
                self.assertEqual(sum(v[0] for v in values), Fraction())
                for model in (1, 2):
                    self.assertEqual(sum(v[model] for v in values), size)

    def test_support_preserves_singletons_and_skips_scoring(self):
        saved = {}
        result = study.run(False, lambda _: fixture()[:12], saved.__setitem__, lambda: None)
        self.assertEqual(result['outcome'], 'UNASSESSABLE_WORD_CLASS_SUPPORT')
        for value in saved.values():
            self.assertTrue(any(r['status'] == 'SINGLETON' for r in value['classes']))
            self.assertTrue(all('off_fold_counts' not in r for r in value['classes']))


if __name__ == '__main__':
    unittest.main()
