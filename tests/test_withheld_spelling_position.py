import hashlib
from itertools import product
import unittest

from tools import E1202 as study


class WithheldSpellingTests(unittest.TestCase):
    def test_hash_is_type_invariant_and_matches_the_declared_prefix(self):
        word = 'qodai'
        digest = hashlib.sha256(b'E1202-spelling-v1\0qodai').hexdigest()
        self.assertEqual(study.spelling(word)[0], digest)
        self.assertEqual(study.spelling(word)[1], 'withheld' if int(digest[:2], 16) < 64 else 'allowed')

    def test_project_removes_every_occurrence_of_a_withheld_type(self):
        candidates = [''.join(s) for s in product('ai', repeat=4)]
        held = next(w for w in candidates if study.spelling(w)[1] == 'withheld')
        keep = next(w for w in candidates if study.spelling(w)[1] == 'allowed')
        rows = [dict(source_index=i, locus=f'f{i}r.1', page=f'f{i}r', group=f'f{i}', fold=i,
                     line=f'{held} {keep} {held} {held}') for i in (1, 3)]
        groups, lines, excluded, counts = study.project(rows, False)
        self.assertEqual((groups, lines, excluded, counts), study.project(rows, True))
        self.assertEqual(counts, dict(allowed=1, withheld=1))
        for page in groups.values():
            self.assertEqual(page['words'], {'allowed': 1, 'withheld': 2})
            self.assertEqual(study.laws.cube([page], 'allowed', study.MAPPING).sum(), 2)
            self.assertEqual(study.laws.cube([page], 'withheld', study.MAPPING).sum(), 4)
        self.assertFalse(study.support(groups)['ready'])

    def test_all_singletons_count_in_denominator_but_have_no_target(self):
        rows = [dict(source_index=1, locus='f1r.1', page='f1r', group='f1', fold=1, line='a i o')]
        groups, lines, _, _ = study.project(rows, False)
        self.assertEqual(sum(w['glyphs'] for w in lines[0]['words']), 2)
        self.assertTrue(all(not events for events in groups['f1']['events'].values()))
