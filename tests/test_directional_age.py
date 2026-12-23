import hashlib
import json
import unittest
from fractions import Fraction

import numpy as np

from tools import E1193, E1230 as study


def projected(words):
    return dict(glyphs=[study.address.INDEX[glyph] for word in words for glyph in word],
                actual_first=len(words[0]), supplied_tail_words=len(words)-1,
                events=list(study.base.events(words)))


class DirectionalAgeTests(unittest.TestCase):
    def test_reverse_preserves_grouped_units_and_is_an_involution(self):
        words = [['sh', 'a'], ['cth', 'o', 'q'], ['f'], ['cfh', 's', 'i', 'y']]
        text = ' '.join(map(''.join, words))
        reverse = [word[::-1] for word in words[::-1]]
        reverse_text = ' '.join(map(''.join, reverse))
        for audit in (False, True):
            mirrored = study.mirror_line(projected(words), text, audit)
            self.assertEqual(mirrored, projected(reverse))
            self.assertEqual(study.mirror_line(mirrored, reverse_text, audit), projected(words))

    def test_mirrored_fit_matches_the_frozen_recipe_and_structural_zero(self):
        words = [['sh', 'a'], ['cth', 'o', 'q'], ['f'], ['cfh', 's', 'i', 'y']]
        text = ' '.join(map(''.join, words))
        for audit in (False, True):
            lines = [study.mirror_line(projected(words), text, audit)]
            tables, _, visits, stops = study.address.fit(lines, audit)
            hybrid = E1193.hybrid_table(visits, tables[2], audit)
            original = dict(tables=[tables[1], hybrid, tables[2]], visits=visits, stops=stops, groups=['fixture'])
            aged = dict(counts=study.position.age_cubes(lines, audit), groups=['fixture'])
            direct = study.fit_reverse(lines, audit)
            archived_recipe = study.opened.spaces.frozen_models(original, aged, audit)
            for i in (0, 1, 3):
                np.testing.assert_array_equal(direct[i], archived_recipe[i])
            for age in study.position.AGES:
                np.testing.assert_array_equal(direct[2][age], archived_recipe[2][age])
            np.testing.assert_array_equal(direct[1][-1, -1], 0.)

    def test_full_fold_comparison_matches_in_both_constructions(self):
        base = study.base
        frame = [dict(source_index=i, locus=f'L{i}', page=f'f{i+20}', group=f'f{i+20}', fold=i,
                      line=line) for i, line in enumerate((
                          'a chshq ctholshs k', 'd cthrolsho odchso f', 'p chroa cfhshol qo',
                          'y chshl ckhchshs f', 's cfhkqa chodsh y'))]
        lines, excluded = base.project(frame, False)
        records = []
        for row in lines:
            event_bytes = json.dumps(row['events'], separators=(',', ':')).encode('ascii')
            records.append(dict(source_index=row['source_index'], group=row['group'], locus=row['locus'],
                                event_sha256=hashlib.sha256(event_bytes).hexdigest(),
                                glyphs=len(row['events']), original_count_audit_only=row['supplied_tail_words'],
                                log_coefficients_by_count=[]))
        counts = dict(records=records, excluded=excluded,
                      groups=[dict(group=row['group'], fold=row['fold']) for row in lines],
                      count_fits=[dict(fold=i, mu='1') for i in range(5)])
        prepared, _ = study.opened.prepare(frame, counts, False)
        forward_rows, forward_groups = [], []
        for line in prepared:
            fitted = study.fit_reverse([r for r in prepared if r['fold'] != line['fold']], False)
            full, restricted, opening = study.opened.line_spectra(line['glyphs'], fitted, line['actual_first'], False)
            identity = {key: line[key] for key in ('source_index', 'locus', 'group', 'event_sha256', 'actual_first')}
            identity.update(glyphs=len(line['glyphs']), tail_glyphs=len(line['events']))
            scored, group = study.opened.leaf_scores(line['group'], [
                dict(identity=identity, full=full, restricted=restricted, opening=opening)], Fraction(1), False)
            forward_rows.extend(scored)
            forward_groups.append(group)
        forward = dict(rows=forward_rows, groups=forward_groups, excluded=excluded,
                       gain=base.bootstrap(forward_groups, 1228000),
                       totals=dict(lines=5, groups=5, glyphs=sum(row['glyphs'] for row in forward_rows)))
        producer, auditor = [study.evaluate(frame, counts, forward, 0, audit, lambda: None) for audit in (False, True)]
        base.near(producer, auditor)
        for fit in producer['fits']:
            self.assertEqual(len(fit['groups']), 4)
            self.assertNotIn(f'f{20+fit["fold"]}', fit['groups'])
        self.assertEqual(producer['totals'], forward['totals'])

    def test_decision_requires_both_views(self):
        positive = dict(mean=.006, low=.0001, high=.01)
        negative = dict(mean=-.006, low=-.01, high=-.0001)
        equivalent = dict(mean=0., low=-.003, high=.003)
        for first, second, result in ((positive, positive, 'FORWARD_AGE_GAIN'),
                                      (negative, negative, 'REVERSE_AGE_GAIN'),
                                      (equivalent, equivalent, 'AGE_GAIN_EQUIVALENT'),
                                      (positive, equivalent, 'UNRESOLVED')):
            self.assertEqual(study.decision({name: {'forward_minus_reverse_age': row}
                                             for name, row in zip(('ZL', 'IT'), (first, second), strict=True)}), result)
