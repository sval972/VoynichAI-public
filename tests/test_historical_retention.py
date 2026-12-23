import json
import unittest

from tools import E1251 as study


def row(index, page, line, word, marked=False):
    common = dict(record_id=f'w{index}', byte_start=index, page_event_path=page,
                  line_event_path=line, status='accepted', reason=None, dipl=word)
    if marked:
        return dict(common, facs='°', spans=[{'facs': {'text': '°'}, 'dipl': {'text': word}}],
                    outside_chunks=['', ''], **{'class': 'marked_changed'})
    return dict(common, facs=word, spans=[], outside_chunks=[word], **{'class': 'unchanged'})


def encoded(rows):
    return [json.dumps(value).encode() for value in rows]


def fixture(pages=12, avoidance=False):
    alignment, runs = [], []
    for i in range(pages):
        page = f'p{i}'
        for j, marked in enumerate([1, 0, 1, 0] if avoidance else [1, 1, 0, 0]):
            line = f'{page}.l{j}'
            start = len(alignment)
            words = [row(start, page, line, 'við'), row(start+1, page, line, 'menn', marked),
                     row(start+2, page, line, 'var')]
            alignment.extend(words)
            runs.append(dict(run_id=f'run{len(runs)}', page_event_path=page, line_event_path=line,
                             record_ids=[word['record_id'] for word in words]))
    return encoded(alignment), encoded(runs)


class TestHistoricalRetention(unittest.TestCase):
    def test_layout_partition_and_exclusion(self):
        page, line = 'p1', 'p1.l1'
        words = [row(i, page, line, w) for i, w in enumerate(('a', 'b', 'c', 'd', 'e'))]
        words[2].update(status='excluded', reason='separator')
        runs = [dict(run_id=f'run{i}', page_event_path=page, line_event_path=line, record_ids=ids)
                for i, ids in enumerate((['w0', 'w1'], ['w3', 'w4']))]
        result = study.prepare(encoded(words), encoded(runs), False, lambda: None, False)
        self.assertEqual(result['omitted_run_initial'], ['w0', 'w3'])
        self.assertEqual(result['excluded'][0]['record_id'], 'w2')
        self.assertEqual(result['support']['targets'], 2)
        self.assertTrue(all(r['key'][1] == 'LAST' and r['key'][3] is None for r in result['records']))
        runs[0]['record_ids'].extend(runs.pop()['record_ids'])
        with self.assertRaises(AssertionError):
            study.prepare(encoded(words), encoded(runs), True, lambda: None, False)

    def test_layout_mismatch_refuses(self):
        alignment, runs = fixture(1)
        wrong = json.loads(runs[0])
        wrong['line_event_path'] = 'other'
        runs[0] = json.dumps(wrong).encode()
        with self.assertRaises(AssertionError):
            study.prepare(alignment, runs, False, lambda: None, False)

    def test_marks_are_aligned_not_just_different_strings(self):
        alignment, runs = fixture(1)
        wrong = json.loads(alignment[1])
        wrong['spans'][0]['dipl']['text'] = 'other'
        alignment[1] = json.dumps(wrong).encode()
        with self.assertRaises(AssertionError):
            study.prepare(alignment, runs, True, lambda: None, False)

    def test_avoidance_and_gate(self):
        result, _ = study.run(*fixture(avoidance=True), True, lambda: None, False)
        self.assertEqual(result['outcome'], 'HISTORICAL_AVOIDANCE_SUPPORTED')
        result, summary = study.run(*fixture(11), False, lambda: None, False)
        self.assertEqual(result['outcome'], 'UNASSESSABLE_HISTORICAL_RETENTION')
        self.assertEqual(summary, {})

    def test_neighbor_condition_uses_expanded_endings(self):
        alignment, runs = fixture(1)
        word = json.loads(alignment[0])
        alignment[0] = json.dumps(row(0, word['page_event_path'], word['line_event_path'], word['dipl'], True)).encode()
        result, _ = study.run(alignment, runs, False, lambda: None, False)
        second = [r for r in result['records'] if r['key'][1] == 'SECOND']
        self.assertEqual(len(second), 1)
        self.assertEqual(second[0]['key'][2:], ['ð', 'r'])
        self.assertEqual(second[0]['counts'], [[0, 2], [1, 2], [2, 2]])


if __name__ == '__main__':
    unittest.main()
