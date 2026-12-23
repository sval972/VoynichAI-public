import unittest,itertools,math,copy
from fractions import Fraction as F
import numpy as np
from src.statistics.boundary_masks import WordMaskLaw
from src.statistics.boundary_masks_v2 import evaluate_mask
from src.statistics.empirical_mask_ablation import LMOnlyMask,validate_original
from src.statistics.empirical_mask_evaluation import summarize
from tools.E1121_lm_oracle import LMOracle

def snapshot():return WordMaskLaw([[tuple('ay'),tuple('qa'),tuple('ay')],[tuple('q'),tuple('a')],[tuple('ya'),tuple('qy')]],tuple('aqy')).snapshot()
class AblationTests(unittest.TestCase):
    def test_exact_complete_word_densities_all_contexts(self):
        s=snapshot();m=LMOnlyMask(s);o=LMOracle(s)
        for n in range(1,5):
            for word in itertools.product('aqy',repeat=n):
                for previous in (None,'a','y'):
                    stream=word if previous is None else (previous,*word);j=0 if previous is None else 1
                    base=o.p.lm_probability(word,'ALL');target=o.targets[None if previous is None else previous=='y'];p=base*(target/o.m_L if word[0]=='q' else (1-target)/(1-o.m_L))
                    self.assertAlmostEqual(m.weights(stream)[j][-1],math.log(float(p)),12)
                    self.assertAlmostEqual(o.weights(stream)[j][-1],math.log(float(p)),12)
    def test_event_mass_and_snapshot(self):
        s=snapshot();m=LMOnlyMask(s);o=LMOracle(s);self.assertEqual(m.snapshot(),o.snapshot())
        self.assertNotEqual(m.lm_mass,m.mix_mass)
        for p in m.targets.values():
            self.assertEqual(m.lm_mass*p/m.lm_mass,p)
            self.assertEqual((1-m.lm_mass)*(1-p)/(1-m.lm_mass),1-p)
            self.assertEqual(p+1-p,1)
    def test_exact_mask_normalization(self):
        s=snapshot();m=LMOnlyMask(s);o=LMOracle(s);stream=tuple('ayqya');weights=m.weights(stream)
        for k in range(1,len(stream)+1):
            possibilities=list(itertools.combinations(range(1,len(stream)),k-1));raw={}
            for cuts in possibilities:
                bounds=(0,*cuts,len(stream));p=F(1)
                for a,b in zip(bounds,bounds[1:]):
                    w=stream[a:b];target=o.targets[None if a==0 else stream[a-1]=='y'];p*=o.p.lm_probability(w,'ALL')*(target/o.m_L if w[0]=='q' else (1-target)/(1-o.m_L))
                raw[cuts]=p
            z=sum(raw.values())
            for cuts,p in raw.items():
                r=evaluate_mask(weights,cuts);self.assertAlmostEqual(r['log_probability'],math.log(float(p/z)),12);self.assertAlmostEqual(sum(r['marginals']),k-1,12)
    def test_snapshot_reconstruction_and_support_refusal(self):
        s=snapshot();bad=copy.deepcopy(s);bad['prior']['words'][0]['entries'][0][1]+=1
        with self.assertRaises(ValueError):LMOnlyMask(bad)
        m=LMOnlyMask(s)
        with self.assertRaises(ValueError):m.weights(('outside',))
    def test_original_identity_and_group_isolation(self):
        model=dict(fit_groups=['f2'],evaluation_groups=['f1'],evaluation_source_indices=[0]);line=dict(fold=0,group='f1',source_index=0,words=[['a'],['q'],['y']],stream=['a','q','y'],cuts=[1,2],n_words=3,n_gaps=2)
        self.assertTrue(validate_original(line,model,0))
        for key,value in [('group','f2'),('cuts',[1]),('source_index',1),('fold',2)]:
            bad=dict(line);bad[key]=value
            with self.assertRaises(ValueError):validate_original(bad,model,0)
    def test_group_and_paired_score(self):
        rows=[dict(group=g,fold=i,n_gaps=10,evaluation={'GAP4':dict(bits=4.,brier_sum=3.),'MIX':dict(bits=2.,brier_sum=1.),'LM':dict(bits=3.,brier_sum=2.)}) for i,g in enumerate(('a','b','c'))]
        s=summarize(rows)
        for pair in ('mix_over_lm','lm_over_gap'):
            self.assertAlmostEqual(s['gains'][pair]['equal_group'],.1);self.assertAlmostEqual(s['gains'][pair]['low'],.1)
        self.assertTrue(s['primary'] and s['calibration'])
        from tools.audit_E1121 import scores,close
        close(s,scores(rows))
if __name__=='__main__':unittest.main()
