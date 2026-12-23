from fractions import Fraction
import unittest
from unittest.mock import patch

from tools import E1184 as study


class PrimitiveShelfTests(unittest.TestCase):
    def test_dead_stock_threshold_equivalence_and_primitive_counts(self):
        s = study.SPACE
        t = study.Tablet
        stock = {(s, s): [t('a', 1, 2), t('q', 1, 4)], ('a', s): [t('a', 1, 6)],
                 ('q', s): [t('q', 1, 3)], (s, 'q'): [t('a', 1, 2), t('a', 2, 4)],
                 ('g', 'g'): [t('g', 1, 7)]}
        reservoir = [t('q', 8, 2)]
        states = study.reach(stock, study.start_states(reservoir))
        self.assertEqual(states, study.audit_reach(stock, study.start_states(reservoir)))
        self.assertNotIn(('g', 'g', 0), states)
        expected = study.diagnostics(stock, states)
        self.assertEqual(expected['reachable_tablets'], 21)
        with patch.object(study, 'EXPECTED', expected):
            result = study.calculation(stock, reservoir, False, None, lambda: None)
            audit = study.calculation(stock, reservoir, True, result, lambda: None)
        self.assertEqual(result['primitive_main_tablets'], 6)
        self.assertEqual(result['primitive_start_tablets'], 1)
        self.assertEqual(audit['status'], 'AUDIT_PASS')
        merged = next(row for row in result['compartments'] if row['address'] == [s, 'q'])
        self.assertEqual(merged['classes'][0]['original_thresholds'], [1, 2])

    def test_thresholds_that_straddle_reachable_ages_remain_distinct(self):
        s = study.SPACE
        t = study.Tablet
        stock = {(s, s): [t('q', 5, 1)], (s, 'q'): [t('q', 5, 1)],
                 ('q', 'q'): [t('q', 3, 1), t('q', 5, 1)], ('q', s): [t('q', 1, 1)]}
        states = study.reach(stock, {(s, s, 0)})
        ages = study.ages_by_address(states)['q', 'q']
        self.assertEqual(ages, [3, 4, 5])
        mass, n = study.audit_classes(stock, ('q', 'q'), ages)
        self.assertEqual(mass, {('q', 0): Fraction(1, 2), ('q', 2): Fraction(1, 2)})
        self.assertEqual(n, 2)
        reduced, _ = study.primitive(stock, states)
        self.assertEqual(reduced['q', 'q'], stock['q', 'q'])
        surviving = Fraction(1)
        endings = {}
        state = (s, s, 0)
        for age in range(1, 6):
            row = study.kernel(reduced, state)
            endings[age] = surviving * row.get(('q', True), 0)
            surviving *= row.get(('q', False), 0)
            state = state[1], 'q', age
        self.assertEqual(surviving, 0)
        self.assertEqual(sum(endings.values()), 1)
        self.assertEqual([endings[i] for i in (3, 4, 5)], [Fraction(1, 2), Fraction(1, 4), Fraction(1, 4)])

    def test_empty_state_is_visible_and_csv_guards_reject(self):
        starts = {(study.SPACE, study.SPACE, 0)}
        self.assertEqual(study.diagnostics({}, study.reach({}, starts))['reachable_empty_states'], 1)
        header = ','.join(study.FIELDS) + '\n'
        with self.assertRaises(AssertionError):
            study.parse_inventory((header + 'SPACE,SPACE,q,0,14,RESTART,1\n').encode())
        valid = study.parse_inventory((header + 'SPACE,SPACE,q,1,14,RESTART,1\n').encode())
        self.assertEqual(valid[study.SPACE, study.SPACE], [study.Tablet('q', 1, 14)])
        with self.assertRaises(AssertionError):
            study.parse_inventory(b'other,fields\nno,admission\n')


if __name__ == '__main__':
    unittest.main()
