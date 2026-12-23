import unittest

from tools import E1292 as study


class HistoricalVariantGainTests(unittest.TestCase):
    def fixture(self):
        rows = []
        pairs = [('aaa aao', 'aaa aao'), ('aao aaa', 'aao aaa'),
                 ('aaa aoa', 'aaa oaa'), ('aoa aaa', 'oaa aaa')]
        for fold in range(2):
            for n, forms in enumerate(pairs):
                key = f'p{fold}.line{n}'
                rows.append(dict(run=key, page=f'p{fold}', line=f'line{n}', fold=fold,
                                 ids=[key+'.w1', key+'.w2'],
                                 forms={f: tuple(tuple(w) for w in text.split())
                                        for f, text in zip(study.FORMS, forms, strict=True)}))
        return rows

    def test_frozen_geometry_and_shared_eligible_donors(self):
        result, _, mappings, queries = study.prepare(self.fixture(), lambda: None)
        self.assertEqual(result['support']['selected'], 4)
        self.assertFalse(result['support']['passes'])
        self.assertEqual(set(mappings[0]), {'a', 'o'})
        for entry, _, _, donors in queries:
            self.assertTrue(donors)
            for donor_id in entry['donor_ids']:
                self.assertLess(int(donor_id.split('.')[1][-1]), entry['line_rank']-1)
                self.assertEqual(donor_id.split('.')[0], entry['page'])

    def test_forward_backward_probabilities_and_paired_fit(self):
        result, admitted, mappings, queries = study.prepare(self.fixture(), lambda: None)
        a, b = {}, {}
        study.evaluate(a, admitted, mappings, queries, False, lambda: None)
        study.evaluate(b, admitted, mappings, queries, True, lambda: None)
        study.base.near(a, b, 'owned historical controls')
        self.assertEqual(len(a['scored']), result['support']['selected'])
        row = a['scored'][0]['readings']
        self.assertEqual(set(row), set(study.FORMS))
        self.assertEqual(set(row['facs']['scores']), set(study.gain.MODELS))
        fit = study.fit(admitted[:4], 'facs', mappings[1], False, lambda: None)
        self.assertEqual(fit[1].shape, (4, 4, 3))
        self.assertEqual(float(fit[1][3, 3].sum()), 0.)
        self.assertAlmostEqual(float(fit[1][0, 3].sum()), 1.)

    def test_receipt_records_decoded_sources(self):
        result = dict(outcome='UNASSESSABLE_HISTORICAL_VARIANTS', summaries={}, support={})
        receipt = study.receipt(result, True, {}, list(study.SOURCES), {'runs': 24}, 0)
        self.assertEqual(receipt['status'], 'AUDIT_PASS')
        self.assertEqual(receipt['decoded'], {'runs': 24})
        self.assertEqual(set(receipt['sources_consumed']), set(study.SOURCES))


if __name__ == '__main__':
    unittest.main()
