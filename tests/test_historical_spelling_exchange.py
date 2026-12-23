import json
import unittest

from tools import E1241 as study


class HistoricalExchangeTests(unittest.TestCase):
    def test_read_separately_preserves_exact_unicode_and_rejections(self):
        rows = [dict(record_id='a', status='accepted', page_event_path='p1', reason='', **{'class': 'marked_changed'},
                     facs='áoðte', dipl='áoðter'),
                dict(record_id='b', status='excluded', page_event_path='p1', reason='alignment')]
        stream = [json.dumps(row, ensure_ascii=False).encode('utf-8') for row in rows]
        admitted, excluded, statuses, _ = study.read_occurrences(stream, lambda: None)
        self.assertEqual(admitted[0]['words'], (tuple('áoðte'), tuple('áoðter')))
        self.assertEqual(excluded[0]['reason'], 'alignment')
        self.assertEqual(dict(statuses), dict(accepted=1, marked_changed=1, excluded=1))

    def test_both_readings_preserve_factors_on_the_same_pairs(self):
        rows = [dict(id='a', page='p1', fold=0, words=(tuple('áoðte'), tuple('áoðter'))),
                dict(id='b', page='p1', fold=0, words=(tuple('roðke'), tuple('roðker'))),
                dict(id='c', page='p1', fold=0, words=(tuple('soðke'), tuple('soðke')))]
        for audit in (False, True):
            pairs, unmatched = study.paired_occurrences(rows, audit)
            self.assertEqual(unmatched, ['c'])
            self.assertEqual([(a['id'], b['id']) for a, b in pairs], [('a', 'b')])
            facs, dipl = study.orbit(*pairs[0], audit)
            self.assertTrue(facs[1] and dipl[1])
            self.assertEqual(facs[0][2], tuple('áoðke'))
            self.assertEqual(dipl[0][2], tuple('áoðker'))

    def test_off_fold_counts_and_paired_score(self):
        def row(i, fold, a, b):
            return dict(id=str(i), page=f'p{fold}', fold=fold, category='marked_changed',
                        words=(tuple(a), tuple(b)))
        a, b = row(0, 0, 'áoðte', 'áoðter'), row(1, 0, 'roðke', 'roðker')
        donor = row(2, 1, 'áoðte', 'áoðker')
        for audit in (False, True):
            prepared, unmatched, support = study.prepare([a, b, donor], audit)
            self.assertFalse(support['passes'])
            self.assertEqual(unmatched, ['2'])
            scores = study.evaluate([a, b, donor], prepared, audit, lambda: None)
            self.assertEqual(scores['records'][0]['counts'], [[1, 0, 0, 0], [0, 0, 1, 0]])
            self.assertEqual(scores['effects']['facs_minus_dipl']['summary']['mean'], 1.)
