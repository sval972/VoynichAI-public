import unittest
import hashlib
import json

import numpy as np

from tests.test_directional_age import projected
from tools import E1235 as study


class InteriorCutControlTests(unittest.TestCase):
    def test_control_keeps_edge_words_and_transforms_both_directions_equally(self):
        words = [['sh', 'a'], ['q'], ['o', 'd', 'a'], ['ch', 'y'], ['f', 's', 'a', 'r'], ['cth', 'a']]
        changed = []
        for source in range(20):
            line = dict(projected(words), group='f20', source_index=source)
            output = study.control_line(line, 'ZL_EVA', False)
            self.assertEqual(output, study.control_line(line, 'ZL_EVA', True))
            forward, reverse, altered = output
            self.assertEqual(forward['glyphs'], line['glyphs'])
            self.assertEqual(reverse['glyphs'], line['glyphs'][::-1])
            lengths = study.word_lengths(forward, False)
            self.assertEqual(study.word_lengths(reverse, True), lengths[::-1])
            self.assertEqual((lengths[0], lengths[-1]), (2, 2))
            self.assertEqual(sorted(lengths[1:-1]), [1, 2, 3, 4])
            changed.append(altered)
        self.assertTrue(any(changed))

    def test_keep_short_and_repeated_length_cases_in_the_cohort(self):
        for lengths in ([2, 3, 4], [3, 2, 2, 2, 1]):
            for audit in (False, True):
                self.assertEqual(study.permute_lengths(lengths, 'IT_EVA', 'f20', 7, audit), lengths)

    def test_control_scores_match_frozen_unspaced_solver(self):
        words = [['sh', 'a'], ['q'], ['o', 'd', 'a'], ['ch', 'y'], ['f', 's', 'a', 'r'], ['cth', 'a']]
        line = dict(projected(words), group='f20', source_index=8)
        results = []
        for audit in (False, True):
            forward, reverse, _ = study.control_line(line, 'ZL_EVA', audit)
            result = []
            for query in (forward, reverse, projected([['a'], ['sh'], ['q']])):
                tables, hazard, _, _ = study.address.fit([forward, reverse], audit)
                full = tables[2]
                model = full, full, {a: full[:-1, :-1] for a in study.opened.spaces.position.AGES}, hazard
                endpoint = study.EndpointWords(full, hazard, study.base.AGE_CAP, audit)
                actual = study.spectra(query, model, endpoint, audit)
                expected, _, _ = study.opened.line_spectra(query['glyphs'], model, query['actual_first'], audit)
                np.testing.assert_allclose(actual[0, 2:], expected[0, :-1], rtol=0, atol=1e-12)
                result.append(actual)
            results.append(result)
        for a, b in zip(*results, strict=True):
            np.testing.assert_allclose(a, b, rtol=0, atol=1e-12)

    def test_small_support_gate_fails_without_dropping_rows(self):
        frame = [dict(source_index=i, locus=f'L{i}', page=f'f{i+20}', group=f'f{i+20}', fold=i, line='a chshq k')
                 for i in range(5)]
        projected_lines, excluded = study.base.project(frame, False)
        records, old = [], []
        for raw, row in zip(frame, projected_lines, strict=True):
            digest = hashlib.sha256(json.dumps(row['events'], separators=(',', ':')).encode()).hexdigest()
            records.append(dict(row, event_sha256=digest, glyphs=len(row['events']), original_count_audit_only=2,
                                log_coefficients_by_count=[]))
            n = len(study.opened.decode_stream(raw['line'].replace(' ', ''), False))
            old.append(dict(source_index=row['source_index'], group=row['group'], fold=row['fold'], glyphs=n))
        for audit in (False, True):
            pairs, _, support = study.prepare(frame, dict(records=records, excluded=excluded),
                                              dict(rows=old, excluded=excluded), 'ZL_EVA', audit)
            self.assertEqual(len(pairs), 5)
            self.assertEqual(support, dict(lines=0, groups=0, fitting=[0]*5, passes=False))
