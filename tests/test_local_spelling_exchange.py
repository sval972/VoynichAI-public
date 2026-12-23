import unittest

from tools import E1240 as study


def word(source, spelling, previous='q', terminal=False, fold=0, group='f20'):
    return dict(source_index=source, word=tuple(spelling), previous=previous, terminal=terminal, fold=fold,
                group=group, locus=f'L{source}', position=1)


class LocalExchangeTests(unittest.TestCase):
    def test_exchange_preserves_local_factors_and_pair_selection(self):
        rows = [word(1, 'abcde'), word(2, 'rbcfe', previous='o'), word(3, 'sbcge'), word(4, 'tbcge')]
        for audit in (False, True):
            pairs, unmatched = study.pair_occurrences(rows, audit)
            self.assertEqual(unmatched, [])
            self.assertEqual([tuple(r['source_index'] for r in p) for p in pairs], [(1, 2), (3, 4)])
            orbit, mutable = study.exchange(*pairs[0], audit)
            self.assertTrue(mutable)
            self.assertEqual(orbit[2:], (tuple('abcfe'), tuple('rbcde')))
            changed = [dict(rows[0], word=orbit[2]), dict(rows[1], word=orbit[3]), *rows[2:]]
            observed, _ = study.pair_occurrences(changed, audit)
            self.assertEqual([tuple(r['source_index'] for r in p) for p in observed], [(1, 2), (3, 4)])
            self.assertFalse(study.exchange(*pairs[1], audit)[1])

    def test_vocabulary_excludes_entire_query_fold(self):
        a, b = word(1, 'abcde'), word(2, 'rbcfe')
        orbit, mutable = study.exchange(a, b, False)
        rows = [(a['group'], 0, orbit, dict(mutable=mutable))]
        occurrences = [a, b, word(3, 'abcde', fold=1, group='f21'),
                       word(4, 'rbcde', fold=0, group='f22')]
        for audit in (False, True):
            result = study.evaluate(occurrences, rows, {}, 0, audit)
            self.assertEqual(result['pairs'][0]['counts'], [1, 0, 0, 0])
            self.assertEqual(result['totals'], dict(original=1, exchanged=0, words=2))

    def test_frame_projection_and_support_refusal(self):
        frame = [dict(source_index=i, locus=f'L{i}', page='f20', group='f20', fold=0, line=text)
                 for i, text in enumerate(('q aodte k', 'o rodke k'))]
        for audit in (False, True):
            occurrences, rows, result = study.prepare(frame, audit)
            self.assertEqual(len(occurrences), 4)
            self.assertEqual(len(rows), 1)
            self.assertFalse(result['support']['passes'])
