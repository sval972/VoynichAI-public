import json
import unittest

from tests.test_historical_retention import encoded, row
from tools import E1256 as study


def fixture():
    alignment, runs = [], []
    mids = 'eidklyrtnmsp'
    for i, c in enumerate(mids):
        pages = [f'p{i}.{j}' for j in range(20)]
        left = pages[0]
        right = next(p for p in pages if study.historical.historical.fold(p) != study.historical.historical.fold(left))
        for page in (left, right):
            for j in range(2):
                start = len(alignment)
                line = f'{page}.{j}'
                before = row(start, page, line, 'o')
                target = row(start+1, page, line, f'aoa{c}a', True)
                substitute = mids[(i+1) % len(mids)]
                target.update(facs=f'aoa{substitute}a', outside_chunks=['aoa', 'a'],
                              spans=[dict(facs=dict(text=substitute), dipl=dict(text=c))])
                alignment.extend((before, target))
                runs.append(dict(run_id=f'run{len(runs)}', page_event_path=page, line_event_path=line,
                                 record_ids=[before['record_id'], target['record_id']]))
    return encoded(alignment), encoded(runs)


class TestHistoricalWordTransitions(unittest.TestCase):
    def test_pairing_never_substitutes_view_only_forms(self):
        words = [dict(id='f', page='p', line='l', fold=0, category='marked_changed', run='run0',
                      forms={'facs': tuple('abaca'), 'dipl': tuple('abc')}),
                 dict(id='d', page='p', line='l', fold=0, category='marked_changed', run='run0',
                      forms={'facs': tuple('abc'), 'dipl': tuple('abaca')})]
        result, common, _ = study.prepare(words, True, lambda: None)
        self.assertEqual(common, [])
        self.assertEqual(result['support']['selections'], dict(BOTH=0, FACS_ONLY=1, DIPL_ONLY=1, NEITHER=0))
        self.assertFalse(result['support']['passes'])

    def test_run_cannot_bridge_an_excluded_word(self):
        words = [row(i, 'p', 'l', 'aoaoa') for i in range(3)]
        words[1].update(status='excluded', reason='gap')
        runs = [dict(run_id='run0', page_event_path='p', line_event_path='l', record_ids=['w0', 'w2'])]
        with self.assertRaises(AssertionError):
            study.targets(encoded(words), encoded(runs), False, lambda: None, False)

    def test_rebuilt_forms_must_match(self):
        alignment, runs = fixture()
        tampered = json.loads(alignment[1])
        tampered['outside_chunks'][0] = 'zzz'
        alignment[1] = json.dumps(tampered).encode()
        with self.assertRaises(AssertionError):
            study.targets(alignment, runs, True, lambda: None, False)

    def test_common_outcome_and_no_word_spelling_in_score_records(self):
        result, summary = study.run(*fixture(), False, lambda: None, False)
        self.assertEqual(result['support']['selections']['BOTH'], 48)
        self.assertEqual(summary['facs_minus_dipl']['mean'], 0.)
        self.assertEqual(result['outcome'], 'HISTORICAL_FORM_GAIN')
        self.assertEqual(result['scored']['facs']['contrasts']['attestation']['indices'], result['paired']['indices'])
        record = result['scored']['facs']['classes'][0]
        self.assertNotIn('variants', record)
        self.assertNotIn('word', record['occurrences'][0])


if __name__ == '__main__':
    unittest.main()
