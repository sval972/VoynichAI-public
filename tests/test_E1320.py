import json
import unittest

from src.statistics.continuous_line import ContinuousLine
from tests.test_q_lag_transport import encode, occurrence
from tools import E1320 as study


class AnchorTransportTests(unittest.TestCase):
    def test_owned_two_phase_ledgers_and_spelling_length_engines(self):
        glyphs = tuple('abq')
        left = ContinuousLine(['a ab ab', 'aa a q', 'a a ba'], glyphs).lm.snapshot()
        right = ContinuousLine(['q bb bb', 'b b aq', 'ab b b'], glyphs).lm.snapshot()
        profiles = dict(A=left, B=right)
        kernel = {c:study.spelling.kernel(study.ConditionalWordSampler(s)) for c,s in profiles.items()}
        models = [dict(fold=f, newfit=False, prior_A='1/2', profiles=profiles, global_snapshot=left,
                       kernels=dict(prior_A='1/2', models={'FULL_PROFILE':kernel})) for f in range(5)]
        bundle = dict(models=dict.fromkeys(study.base.VIEWS, models), parameter_only=True, protected_source_reads=0)
        group = 'f200'
        grant = dict(groups=[group], pages=['f200r'])
        split = {group:dict(split='validation', pages=['f200r']), 'f1':dict(split='train')}
        fitting = {v:dict.fromkeys(map(str, range(5)), ['f1']) for v in study.base.VIEWS}
        raw = encode([occurrence(i, group, j, word)
                      for i, line in enumerate(('q ab ab', 'bb aq ab', 'a b aa'), 1)
                      for j, word in enumerate(line.split(), 1)])
        expected = dict.fromkeys(study.base.VIEWS, 3)
        packets = []
        for audit in (False, True):
            inputs = {study.scope.val_path(v):raw for v in study.base.VIEWS}
            inputs[study.BUNDLE] = json.dumps(bundle).encode()
            result = study.run(audit, inputs.pop, grant, split, fitting, expected, lambda: None)
            self.assertFalse(inputs)
            for view in study.base.VIEWS:
                row, = result['views'][view]['groups']
                self.assertEqual(row['anchor']['source_index'], 1)
                self.assertEqual(row['scored_words'], 6)
                self.assertFalse({'tail','target','context','K','glyphs'} & set(row))
            self.assertEqual(result['outcome'], 'UNASSESSABLE_ANCHOR_SUPPORT')
            packets.append(result)
        study.base.near(packets[1], json.loads(json.dumps(packets[0])), 'owned anchors')

    def test_joint_rule_preserves_margin_and_direction(self):
        winner = dict(mean=.02, low=.005, high=.04)
        self.assertEqual(study.decide(dict.fromkeys(study.base.VIEWS, winner)), 'ANCHOR_SPELLING_ADVANTAGE')
        self.assertEqual(study.decide({'ZL_EVA':winner, 'IT_EVA':dict(winner, mean=.01)}), 'UNRESOLVED')


if __name__ == '__main__':
    unittest.main()
