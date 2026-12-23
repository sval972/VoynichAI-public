import json
import unittest

from tests.test_historical_retention import encoded, row
from tools import E1265 as study


def fixture(n=35):
    alignment, runs = [], []
    for i in range(n):
        page, line = f'p{i}', f'p{i}.l1'
        words = [row(len(alignment)+j, page, line, word)
                 for j, word in enumerate(('o', 'aoa', 'aea', 't'))]
        alignment.extend(words)
        runs.append(dict(run_id=f'run{i}', page_event_path=page, line_event_path=line,
                         record_ids=[word['record_id'] for word in words]))
    return encoded(alignment), encoded(runs)


class TestHistoricalLineOrder(unittest.TestCase):
    def test_membership_and_first_word_are_preserved(self):
        rows, provenance = study.paired_runs(*fixture(1), True, lambda: None, False)
        self.assertEqual(rows[0]['forms']['facs'][0], ('o',))
        self.assertEqual(rows[0]['ids'], ['w0', 'w1', 'w2', 'w3'])
        self.assertEqual(provenance['statuses']['accepted'], 4)

    def test_view_only_mutable_run_does_not_enter_pair(self):
        alignment, runs = fixture(1)
        modified = json.loads(alignment[1])
        modified.update(facs='ioa', outside_chunks=['', 'oa'],
                        spans=[dict(facs=dict(text='i'), dipl=dict(text='a'))], **{'class': 'marked_changed'})
        alignment[1] = json.dumps(modified).encode()
        result = study.run(alignment, runs, False, lambda: None, False)
        self.assertEqual(result['support']['mutable'], {'facs': 0, 'dipl': 1})
        self.assertEqual(result['support']['common'], 0)
        self.assertEqual(result['summaries'], {})

    def test_run_boundary_refuses_skipped_exclusion(self):
        alignment, _ = fixture(1)
        changed = json.loads(alignment[1])
        changed.update(status='excluded', reason='barrier')
        alignment[1] = json.dumps(changed).encode()
        run = dict(run_id='run0', page_event_path='p0', line_event_path='p0.l1', record_ids=['w0', 'w2', 'w3'])
        with self.assertRaises(AssertionError):
            study.paired_runs(alignment, encoded([run]), True, lambda: None, False)

    def test_immutable_short_runs_and_receipt(self):
        words = [row(0, 'p', 'l', 'o')]
        runs = [dict(run_id='run0', page_event_path='p', line_event_path='l', record_ids=['w0'])]
        result = study.run(encoded(words), encoded(runs), True, lambda: None, False)
        self.assertEqual(result['outcome'], 'UNASSESSABLE_HISTORICAL_LINE_ORDER')
        self.assertEqual(result['run_ledger'][0]['readings']['facs']['disposition'], 'SINGLETON')
        self.assertEqual(study.receipt(result, True, {}, [], {}, 0.)['summaries'], {})


if __name__ == '__main__':
    unittest.main()
