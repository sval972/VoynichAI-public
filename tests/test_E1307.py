import json
import unittest
from copy import deepcopy

from tests.test_q_lag_transport import encode, occurrence
from tools import E1307 as study


class TransportTests(unittest.TestCase):
    def test_exact_grant_and_mutation_refusals(self):
        grant = study.base.load(study.transport.GRANT)
        scope = {key: grant[key] for key in study.SCOPE}
        reg = dict(scope, passes_per_file=dict(producer=1, auditor=1))
        auth = dict(reg, status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY', not_a_new_human_reply=True)
        study.check_scope(reg, grant, auth)
        for key, value in [('pages', ['f57r']), ('groups', ['f57']), ('sources', {}),
                           ('passes_per_file', dict(producer=2, auditor=1))]:
            with self.subTest(key=key), self.assertRaises(AssertionError):
                study.check_scope(dict(reg, **{key: value}), grant, auth)

    def test_owned_two_phase_projection_and_redacted_nonpass(self):
        group = 'f20'
        grant = dict(groups=[group], pages=['f20r'])
        split = {group: dict(split='validation', pages=['f20r']), 'f1': dict(split='train')}
        raw = encode([occurrence(i, group, j, word)
                      for i, line in enumerate(('aaa oaa', 'ooo ooo', 'ooo ooa'), 1)
                      for j, word in enumerate(line.split(), 1)])
        fits = {str(f): dict(groups=['f1']) for f in range(5)}
        outcomes = []
        for audit, phase in ((False, 'producer'), (True, 'auditor')):
            files = {}
            for view in study.base.VIEWS:
                files[study.val_path(view)] = raw
                original, aged = study.archive_paths(phase, view)
                files[original] = json.dumps(dict(folds=fits))
                files[aged] = json.dumps(dict(fits=fits))
            result = study.run(audit, grant, split, files.pop, lambda: None,
                               dict.fromkeys(study.base.VIEWS, 3))
            self.assertFalse(files)
            outcomes.append(result)
        self.assertEqual(outcomes[0], outcomes[1])
        self.assertEqual(outcomes[0]['outcome'], 'UNASSESSABLE_VISIBLE_TAIL_TRANSPORT_SUPPORT')
        eligible, = outcomes[0]['results']['ZL_EVA']['eligible']
        self.assertEqual((eligible['word_index'], eligible['fold'], eligible['bridge']),
                         (2, study.fit_index(group), True))
        self.assertFalse({'donor', 'target', 'context'} & set(eligible))

    def test_fit_cannot_contain_validation_group(self):
        fits = {str(f): dict(groups=['f1']) for f in range(5)}
        aged = deepcopy(fits)
        aged['0']['groups'] = ['f20']
        with self.assertRaises(AssertionError):
            study.check_fit_groups(dict(folds=fits), dict(fits=aged),
                                   {'f1': dict(split='train'), 'f20': dict(split='validation')},
                                   dict(groups=['f20']))

    def test_scored_rows_keep_numeric_evidence(self):
        secret = dict(donor=[1], target=[2], context=3, bridge=True)
        result = dict(eligible=[secret], scored=[dict(secret, expected=.4)])
        study.redact(result)
        self.assertEqual(result, dict(eligible=[dict(bridge=True)], scored=[dict(bridge=True, expected=.4)]))


if __name__ == '__main__':
    unittest.main()
