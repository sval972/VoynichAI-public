"""Owned checks for two-glyph carry at word boundaries."""

from collections import Counter
import json
import unittest

from tools import E1272 as study


def frame(groups):
    rows = []
    for j in range(groups):
        group, page = f'f{100+j}', f'f{100+j}r'
        for i in range(24):
            near, far = 'ae'[i % 2], 'ae'[(i//2) % 2]
            word = 'oo' if near == 'a' else 'eo'
            rows.append(dict(source_index=len(rows), locus=f'{page}.{i+1}', page=page, group=group,
                             fold=j % 5, line=f'{far}o {near}y {word}'))
    return rows


class PenultimateCarryTests(unittest.TestCase):
    def test_line_barriers_and_grouped_units(self):
        rows = frame(1)[:4]
        for line, text in zip(rows, ('cho eky oo', 'ao ey', 'a oy oa', 'a ky o ?'), strict=True):
            line['line'] = text
        events, result = study.prepare(rows, True)
        self.assertEqual(study.prepare(rows, False), (events, result))
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]['context'], ['y', 3, 2, True])
        self.assertEqual((events[0]['near'], events[0]['far'], events[0]['target']), ('k', 'ch', 'o'))
        self.assertEqual([row['reason'] for row in result['excluded_lines']],
                         ['NO_THREE_WORD_WINDOW', 'UNSUPPORTED_UNIT_IN_LINE'])
        self.assertEqual(len(result['excluded_targets']), 1)

    def test_held_fold_isolated(self):
        events, _ = study.prepare(frame(5), False)
        original = study.fit(events, False)
        self.assertEqual(original, study.fit(events, True))
        events[0]['target'] = 'q'
        changed = study.fit(events, True)
        self.assertEqual(changed[0], original[0])
        self.assertNotEqual(changed[1], original[1])

    def test_exact_marginals_and_unseen_fallback(self):
        events, _ = study.prepare(frame(5), True)
        events[-1]['near'] = 'q'
        events[-2]['target'] = 'q'
        table = study.fit(events, True)[0]
        study.certify_marginal(table)
        context = tuple(events[0]['context'])
        args = (context, ('m', 'm'), table)
        counts, models = study.probabilities(*args, False)
        self.assertEqual(study.probabilities(*args, True), (counts, models))
        self.assertEqual(counts, [0, 0])
        self.assertEqual(models[0], models[2])
        self.assertEqual(models[1], models[2])
        _, neutral = study.probabilities(('m', 3, 3, False), ('a', 'e'), (Counter(), {}, {}), False)
        self.assertEqual(neutral[0], neutral[2])
        self.assertEqual(sum(neutral[0]), 1)

    def pipeline(self, groups, outcome):
        owned = frame(groups)
        p, a = [study.run(audit, lambda _: owned, lambda: None) for audit in (False, True)]
        self.assertEqual(p['outcome'], outcome)
        study.base.near(a, json.loads(json.dumps(p)))
        p_receipt = study.receipt(p, False, {'owned-producer': 'digest'}, ['owned'], 0.)
        a_receipt = study.receipt(a, True, {'owned-auditor': 'digest'}, ['owned'], 0.)
        self.assertEqual(p_receipt['status'], 'COMPLETE')
        self.assertEqual(a_receipt['status'], 'AUDIT_PASS')
        for key in ('outcome', 'support', 'summaries'):
            study.base.near(a_receipt[key], json.loads(json.dumps(p_receipt))[key])
        return p

    def test_two_glyph_carry_positive_control(self):
        result = self.pipeline(24, 'NEAR_CARRY_ADVANTAGE')
        for r in result['results'].values():
            self.assertEqual(r['support']['targets'], len(r['scored']))

    def test_failed_gate_produces_no_scores(self):
        result = self.pipeline(5, 'UNASSESSABLE_CARRY_SUPPORT')
        self.assertFalse(result['summaries'])
        self.assertTrue(all('scored' not in r for r in result['results'].values()))
