from collections import Counter
import unittest

from tests.test_uncertain_local_position import fixture as base_fixture
from tools import E1254 as study


def fixture():
    packet, scope, split = base_fixture()
    visits = Counter()
    for row in packet['selected']:
        visit = visits[row['group']]
        visits[row['group']] += 1
        if visit >= 4:
            continue
        after = (False, True, False, True)[visit]
        marked = (True, False, False, True)[visit]
        common = ['oy' if after else 'o', 'qa' if marked else 'a', 'o']
        row['policies'][study.POLICIES[0]]['tokens'] = common + ['aa', 'a']
        row['policies'][study.POLICIES[1]]['tokens'] = common + ['aaa']
    return packet, scope, split


class TestQUncertainSpacing(unittest.TestCase):
    def test_policy_specific_unsupported_line_is_excluded_from_both(self):
        packet, scope, split = fixture()
        first = packet['selected'][0]
        first['policies'][study.POLICIES[0]]['tokens'] = ['o', 'qa', 'o', 'c', 'h']
        first['policies'][study.POLICIES[1]]['tokens'] = ['o', 'qa', 'o', 'ch']
        archives, population = study.paired_projection(packet, scope, split, False, lambda: None)
        self.assertEqual(population['paired_admitted'], 524)
        record = population['dispositions'][0]
        self.assertFalse(record['admitted'])
        self.assertEqual(record['policies'][study.POLICIES[0]]['excluded_reason'], 'UNSUPPORTED_UNIT_IN_LINE')
        self.assertIsNone(record['policies'][study.POLICIES[1]]['excluded_reason'])
        for archive in archives.values():
            self.assertTrue(all(row['locus'] != first['locus'] for page in archive['pages'] for row in page['slots']))

    def test_policy_order_mismatch_refuses(self):
        packet, scope, split = fixture()
        a, b = packet['selected'][0], packet['selected'][41]
        self.assertEqual(a['page'], b['page'])
        policy = study.POLICIES[1]
        a['policies'][policy]['source_index'], b['policies'][policy]['source_index'] = (
            b['policies'][policy]['source_index'], a['policies'][policy]['source_index'])
        with self.assertRaises(AssertionError):
            study.paired_projection(packet, scope, split, True, lambda: None)

    def test_both_original_policies_remain_distinct(self):
        packet, scope, split = fixture()
        archives, population = study.paired_projection(packet, scope, split, True, lambda: None)
        self.assertEqual(population['paired_admitted'], 525)
        self.assertEqual(len(population['original_excluded']), 686)
        self.assertGreater(archives[study.POLICIES[0]]['support']['eligible'],
                           archives[study.POLICIES[1]]['support']['eligible'])


if __name__ == '__main__':
    unittest.main()
