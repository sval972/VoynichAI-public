import unittest

from tools import E1302 as study


class HistoricalIntermediateTests(unittest.TestCase):
    def setup_cases(self):
        target = tuple('ooa'), tuple('ooa')
        donors = [(tuple(a), tuple(b)) for a, b in (('aaa', 'aaa'), ('aaa', 'aaa'),
                                                    ('oaa', 'yyy'), ('ooo', 'ooo'))]
        query = [(dict(fold=0, page='held', line='line', id='word', run='run'), target, ('o', 'o'), donors)]
        mapping = {0: dict(a=0, o=1, y=2)}
        return query, mapping

    def test_deduplicate_within_reading_and_keep_separate_bridge_flags(self):
        queries, mappings = self.setup_cases()
        results = [study.prepare(queries, mappings, i, lambda: None) for i in range(2)]
        for result, pairs in results:
            self.assertEqual(len(pairs), 1)
            self.assertEqual(result['support']['targets'], 1)
            self.assertFalse(result['support']['passes'])
        self.assertTrue(results[0][0]['eligible'][0]['bridge'])
        self.assertFalse(results[1][0]['eligible'][0]['bridge'])

    def test_full_audited_fit_and_conditional_scores(self):
        queries, mappings = self.setup_cases()
        training = dict(fold=1, page='training',
                        forms={form: [tuple(w) for w in ('aaa', 'ooo', 'oaa', 'yyy')] for form in study.FORMS})
        a, pairs = study.prepare(queries, mappings, 0, lambda: None)
        b = dict(a)
        for result, audit in ((a, False), (b, True)):
            study.evaluate(result, pairs, [training], mappings, 'facs', audit, 0, lambda: None)
        study.base.near(a, b, 'owned historical conditional gains')
        self.assertEqual(a['observed_bridges'], 1)
        self.assertGreater(a['expected_bridges'], 0.)
        self.assertLess(a['expected_bridges'], 1.)
        self.assertGreater(a['scored'][0]['gains']['bridge'], 0.)


if __name__ == '__main__':
    unittest.main()
