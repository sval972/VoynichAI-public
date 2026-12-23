from collections import Counter
import json
import unittest
from unittest.mock import patch

import numpy as np

from tools import E1218 as study


class HistoricalAbbreviationEdgeTests(unittest.TestCase):
    def test_reflected_positions_and_unchanged_pool(self):
        for length in range(1, 16):
            word = 'abcdefghijklmnop'[:length]
            direct = list(study.events(word, False))
            self.assertEqual(direct, list(study.events(word, True)))
            self.assertEqual(len(direct), max(0, length - 2))
            self.assertEqual(Counter(a for a, _, _ in direct), Counter(b for _, b, _ in direct))
        self.assertEqual([(a, b) for a, b, _ in study.events('abcdef', True) if a != b], [(3, 4), (4, 3)])

    def test_projection_keeps_paired_decisions_and_exclusions(self):
        rows = [dict(record_id=str(i), status='accepted', page_event_path=f'page-{i}', reason='',
                     facs='abcdef', dipl='abcdeff' if i == 0 else 'abcdef',
                     **{'class': 'marked_changed' if i == 0 else 'unchanged'}) for i in range(123)]
        rows.append(dict(record_id='x', status='excluded', page_event_path='page-0', reason='fixture'))
        source = [json.dumps(row).encode() for row in rows]
        counts = {'accepted': 123, 'excluded': 1, 'marked_changed': 1, 'unchanged': 122}
        with patch.object(study.historical, 'EXPECTED', counts):
            producer = study.project(source, False, lambda: None)
            auditor = study.project(source, True, lambda: None)
        self.assertEqual(producer, auditor)
        self.assertEqual(len(producer[0]), 123)
        self.assertEqual(len(producer[1]), 124)
        self.assertEqual(producer[1][-1]['reason'], 'fixture')

    def test_matched_fit_census_and_shared_alphabet(self):
        words = dict(facs=['abcdef', 'abc'], dipl=['abcdeff', 'abc'])
        page = dict(chars={form: Counter(''.join(words[form])) for form in study.FORMS},
                    events={form: Counter(event for word in words[form] for event in study.events(word, False))
                            for form in study.FORMS})
        mapping = study.historical.alphabet([page])
        for form in study.FORMS:
            first = study.fit([page], form, mapping, False)
            second = study.fit([page], form, mapping, True)
            np.testing.assert_array_equal(first[3], second[3])
            np.testing.assert_array_equal(first[3][0].sum(axis=0), first[3][1].sum(axis=0))
            result = study.score(page, form, mapping, first, False)
            self.assertAlmostEqual(result['gains']['end_minus_start'],
                                   result['gains']['end_minus_pooled'] - result['gains']['start_minus_pooled'])
            self.assertEqual(result['shifted'], 2)

    def test_direction_requires_margin_and_excluding_zero(self):
        for row, expected in [(dict(mean=.02, low=.01, high=.04), 'FAC_LARGER'),
                              (dict(mean=-.02, low=-.04, high=-.01), 'DIPL_LARGER'),
                              (dict(mean=.02, low=-.01, high=.04), 'UNRESOLVED')]:
            self.assertEqual(study.decide({'end_minus_start': {'facs_minus_dipl': row}}), expected)
