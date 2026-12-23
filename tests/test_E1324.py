import math
import unittest

from src.statistics.continuous_line import ContinuousLine
from src.statistics.profile_joint_generation import count_log
from tools import E1324 as s


class FrozenBoundaryRoleTransportTests(unittest.TestCase):
    def test_three_model_conditional_scores_use_the_same_integrated_fit(self):
        folds = [dict(fold=j, prior_A='1/2', mu=str(j+3)) for j in range(5)]
        role = s.role
        weights = [math.exp(count_log([5],f['mu'])) for f in folds]
        shape = {m:[.13+.02*(k+j) for j in range(5)] for k,m in enumerate(role.MODELS)}
        conditional = {m:[.2+.05*(j+2*k) for j in range(5)] for k,m in enumerate(role.MODELS)}

        def packet(length_only):
            return [dict(K=5, component_log_probabilities={
                str(j):{m:dict.fromkeys(s.original.CLASSES, math.log(
                    shape[m][j]*(1 if length_only else conditional[m][j]))) for m in role.MODELS}
                for j in range(5)})]

        results = []
        for side in (s.scope.transport.production, s.scope.transport.oracle):
            totals, gains = s.evaluate_group(packet(False), packet(True), folds, side.evaluate)
            for m in role.MODELS:
                numerator = sum(w*a*p for w,a,p in zip(weights,shape[m],conditional[m],strict=True))
                denominator = sum(w*a for w,a in zip(weights,shape[m],strict=True))
                self.assertAlmostEqual(totals[m]['logp_conditional'], math.log(numerator/denominator))
            for event in ('spelling','lengths','conditional'):
                self.assertAlmostEqual(gains['full_minus_role'][event]+gains['role_minus_emission'][event],
                                       gains['full_minus_emission'][event])
            results.append((totals, gains))
        s.base.near(list(results[0]), list(results[1]))

    def test_frozen_fit_round_trip_scoring(self):
        role = s.role
        left = ['a ab aa', 'ab a aq', 'ba ab a']
        right = ['b bb bb', 'ba q bb', 'ab ba b']
        glyphs = tuple('abq')
        glob = ContinuousLine(left+right,glyphs).lm.snapshot()
        profiles = {c:ContinuousLine(x,glyphs).lm.snapshot() for c,x in zip(s.original.CLASSES,(left,right))}
        bias = {'bias_exact':dict.fromkeys((*glob['alphabet'],role.EOS), '1')}
        kernel = role.spelling.kernel
        full = {c:kernel(s.original.previous.ConditionalWordSampler(p)) for c,p in profiles.items()}
        emission = kernel(role.sampler(s.original.train.TiltRows(glob,bias)))
        fitted = {c:role.role_fit(glob,p,None) for c,p in profiles.items()}
        folds = [dict(fold=j, newfit=False, prior_A='1/2', mu=str(j+3), profiles=profiles,
                      global_snapshot=glob, bias_fits=dict.fromkeys(s.original.CLASSES,bias),
                      kernels=dict(prior_A='1/2', models={role.FULL:full, role.EMISSION:
                                   dict.fromkeys(s.original.CLASSES,emission)})) for j in range(5)]
        records = [dict(K=3,tail='q ba',observed_glyphs=3,group='f200',source_index=1)]
        results = []
        for audit in (False,True):
            engines = [s.prepare_fold(f,fitted,audit,None) for f in folds]
            groups = s.assemble(records,engines,folds,audit,lambda: None)
            self.assertEqual(groups[0]['glyphs'],3)
            self.assertEqual(set(groups[0]), {'group','lines','glyphs','source_indices','logs','contrasts'})
            results.append(groups)
        s.base.near(*results)


if __name__ == '__main__':
    unittest.main()
