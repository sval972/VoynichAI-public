import json
import math
import unittest

from src.statistics.continuous_line import ContinuousLine
from src.statistics.productive_q_words import EOS
from src.statistics.profile_joint_generation import count_log
from tests.test_q_lag_transport import encode, occurrence
from tools import E1322 as study


class LengthConditionalTransportTests(unittest.TestCase):
    def test_ratio_of_fold_mixtures_keeps_count_inside_and_normalizes(self):
        folds = [dict(fold=f, mu=str(3+f), prior_A='1/2') for f in range(5)]
        weights = [math.exp(count_log([5], f['mu'])) for f in folds]
        shape = [.2, .3, .4, .5, .6]
        given = [.15, .25, .35, .45, .55]
        expect = sum(w*s*p for w,s,p in zip(weights,shape,given))/sum(w*s for w,s in zip(weights,shape))
        self.assertGreater(abs(expect-sum(given)/5), .01)

        def packet(masses):
            return [dict(K=5, component_log_probabilities={
                str(f): dict.fromkeys(study.MODELS, dict.fromkeys(study.CLASSES, math.log(p)))
                for f,p in enumerate(masses)})]

        for side in (study.scope.transport.production, study.scope.transport.oracle):
            conditional = []
            for option in (given, [1-p for p in given]):
                totals, gains = study.group_score(packet([s*p for s,p in zip(shape,option)]),
                                                  packet(shape), folds, side.evaluate)
                self.assertEqual(set(gains.values()), {0.})
                conditional.append(math.exp(totals[study.MODELS[0]]['logp_conditional']))
            self.assertAlmostEqual(conditional[0], expect)
            self.assertAlmostEqual(sum(conditional), 1.)

    def test_owned_two_engine_paths_and_aggregate_only_output(self):
        snapshot = ContinuousLine(['a ab ab', 'aa a q', 'b ba b'], tuple('abq')).lm.snapshot()
        bias = {'bias_exact': {u:('2' if u == 'a' else '1') for u in (*snapshot['alphabet'], EOS)}}
        previous, train = study.previous, study.train
        full = previous.spelling.kernel(previous.ConditionalWordSampler(snapshot))
        emission = previous.spelling.kernel(train.sampler(train.TiltRows(snapshot, bias)))
        folds = [dict(fold=f, mu=str(3+f), prior_A='2/3', newfit=False,
                      profiles=dict.fromkeys(study.CLASSES, snapshot), global_snapshot=snapshot,
                      bias_fits=dict.fromkeys(study.CLASSES, bias),
                      kernels=dict(prior_A='2/3', models={
                          study.MODELS[0]:dict.fromkeys(study.CLASSES, full),
                          study.MODELS[1]:dict.fromkeys(study.CLASSES, emission)})) for f in range(5)]
        raw = encode([occurrence(1, 'f200', 1, 'q'), occurrence(1, 'f200', 2, 'ba')])
        grant = dict(groups=['f200'], pages=['f200r'])
        split = {'f200':dict(split='validation', pages=['f200r'])}
        results = []
        for audit in (False, True):
            transport = study.scope.transport.oracle if audit else study.scope.transport.production
            rows = transport.project(study.streams.BytesIO(raw), grant, split, snapshot['alphabet'])
            self.assertEqual(rows[0]['tail'], 'q ba')
            engines = [study.prepare_fold(f, audit) for f in folds]
            result, = study.assemble(rows, engines, folds, audit, lambda: None)
            self.assertEqual(set(result), {'group', 'lines', 'glyphs', 'source_indices', 'logs', 'gains_bits'})
            self.assertEqual(result['glyphs'], 3)
            results.append(result)
        study.base.near(results[0], json.loads(json.dumps(results[1])))


if __name__ == '__main__':
    unittest.main()
