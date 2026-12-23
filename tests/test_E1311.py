import json
import unittest

import numpy as np

from tests.test_q_lag_transport import encode, occurrence
from tools import E1311 as study


class VariantTransportTests(unittest.TestCase):
    def test_owned_two_phase_scored_round_trip_is_redacted(self):
        groups = [f'f{i}' for i in range(200, 212)]
        grant = dict(groups=groups, pages=[g+'r' for g in groups])
        split = {g: dict(split='validation', pages=[g+'r']) for g in groups}
        split['f1'] = dict(split='train')
        rows = []
        for group in groups:
            for line in range(1, 7):
                words = 'aaa aaa oaa' if line == 1 else 'ooo aaa aaa aaa aaa aaa'
                for index, word in enumerate(words.split(), 1):
                    row = occurrence(int(group[1:])*10+line, group, index, word)
                    row['locus'] = f'{group}r.{line}'
                    rows.append(row)
        raw = encode(rows)
        n = len(study.base.UNITS)
        shape = n+1, n+1, n
        zero = np.zeros(shape, dtype=int).tolist()
        fit = dict(groups=['f1'], visits=zero, stops=zero, tables=np.full((3, *shape), 1/n).tolist())
        ages = len(study.variant.mass.spaces.position.AGES)
        age_fit = dict(groups=['f1'], counts=np.zeros((ages, n, n, n), dtype=int).tolist())
        original = json.dumps(dict(folds={str(i): fit for i in range(5)}))
        aged = json.dumps(dict(fits={str(i): age_fit for i in range(5)}))
        expected = dict(lines=72, visible_targets=240,
                        layout=dict(NO_PREVIOUS_LABEL=12, WITH_PREVIOUS_LABEL=60,
                                    NO_DONOR_LENGTH=60, TARGET=240))
        layouts = dict.fromkeys(study.base.VIEWS, expected)
        lengths = dict.fromkeys(study.base.VIEWS, 72)
        results = []
        for audit, phase in ((False, 'producer'), (True, 'auditor')):
            files = {}
            for view in study.base.VIEWS:
                files[study.scope.val_path(view)] = raw
                old, age = study.scope.archive_paths(phase, view)
                files[old], files[age] = original, aged
            result = study.run(audit, grant, split, files.pop, lambda: None, lengths, layouts)
            self.assertFalse(files)
            for view in study.base.VIEWS:
                value = result['results'][view]
                self.assertTrue(value['support']['passes'])
                self.assertEqual(len(value['scored']), 240)
                self.assertEqual(set(value['scored'][0]), study.SCORE_FIELDS)
                self.assertEqual(value['scored'][0]['observed'], [2, 1])
            results.append(result)
        study.base.near(results[1], json.loads(json.dumps(results[0])), 'owned scored round trip')

    def test_unknown_sensitive_field_is_refused(self):
        row = dict.fromkeys(study.TARGET_FIELDS, 0)
        with self.assertRaises(AssertionError):
            study.redact(dict(excluded=[], eligible=[dict(row, donor=['a'])]))
        row = dict.fromkeys(study.IDENTITY_FIELDS-{'fold'}, 0)
        study.redact(dict(eligible=[], excluded=[dict(row, reason='UNSUPPORTED_UNIT_IN_KNOWN_TAIL')]))


if __name__ == '__main__':
    unittest.main()
