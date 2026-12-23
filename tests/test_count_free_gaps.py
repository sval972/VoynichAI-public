import unittest,itertools,math,inspect,copy,json
from fractions import Fraction as F
import numpy as np
from src.statistics.boundary_masks import WordMaskLaw
from src.statistics.count_free_gaps import CountFreeGraph,score_state,predict_gaps,score_gaps
from tools.E1122_gap_oracle import SegmentOracle,score_segments,conditioned_control
from tools.E1120_mask_oracle_v2 import evaluate as fixed_k
def old_model():
    lines=[[tuple('ay'),tuple('qa'),tuple('y')],[tuple('a'),tuple('qy')],[tuple('qa'),tuple('ya'),tuple('q')]]
    return dict(word=WordMaskLaw(lines,tuple('aqy')).snapshot(),fit_source_indices=[0,1,2])
def masks(n):
    for k in range(n):yield from itertools.combinations(range(1,n),k)
def exact_weight(oracle,stream,cuts):
    bounds=(0,*cuts,len(stream));value=oracle.rho*(1-oracle.rho)**len(cuts)
    for a,b in zip(bounds,bounds[1:]):
        w=stream[a:b];target=oracle.lm.targets[None if a==0 else stream[a-1]=='y'];m=oracle.lm.m_L
        value*=oracle.lm.p.lm_probability(w,'ALL')*(target/m if w[0]=='q' else (1-target)/(1-m))
    return value
class FreeGapTests(unittest.TestCase):
    def test_exact_products_partitions_and_marginals(self):
        graph=CountFreeGraph(old_model());oracle=SegmentOracle(old_model());self.assertEqual(graph.snapshot(),oracle.snapshot())
        for n in range(1,5):
            for stream in itertools.product('aqy',repeat=n):
                p=graph.predict(stream);q=oracle.predict(stream);weights={cuts:exact_weight(oracle,stream,cuts) for cuts in masks(n)};z=sum(weights.values())
                self.assertAlmostEqual(p['log_partition'],math.log(float(z)),12)
                self.assertAlmostEqual(p['log_partition'],q['log_partition'],12)
                for cuts,w in weights.items():
                    a=score_state(p,cuts);b=score_segments(q,cuts)
                    self.assertAlmostEqual(a['log_numerator'],math.log(float(w)),12);self.assertAlmostEqual(a['log_probability'],math.log(float(w/z)),12)
                    for key in a:self.assertAlmostEqual(a[key],b[key],11)
                for i,v in enumerate(p['marginals'],1):self.assertAlmostEqual(v,float(sum(w for cuts,w in weights.items() if i in cuts)/z),12)
                self.assertAlmostEqual(p['expected_words'],float(sum((len(cuts)+1)*w for cuts,w in weights.items())/z),12)
    def test_same_k_equivalence_all_masks(self):
        graph=CountFreeGraph(old_model());oracle=SegmentOracle(old_model())
        for stream in (tuple('y'),tuple('aq'),tuple('yqayq'),tuple('qyyaqa')):
            prediction=graph.predict(stream);weights=oracle.lm.weights(stream)
            for cuts in masks(len(stream)):
                control=conditioned_control(prediction,cuts);old=fixed_k(weights,cuts)
                self.assertAlmostEqual(control['log_probability'],old['log_probability'],12)
                np.testing.assert_allclose(control['marginals'],old['marginals'],atol=1e-12,rtol=0)
    def test_geometric_counts_and_first_end_cases(self):
        graph=CountFreeGraph(old_model());r=graph.rho
        self.assertEqual(r,F(7,18));self.assertEqual(sum(r*(1-r)**(k-1) for k in range(1,21))+(1-r)**20,1)
        one=graph.predict(('q',));self.assertEqual(one['expected_words'],1);self.assertEqual(score_state(one,())['bits'],0.)
        stream=tuple('ayqa');p=graph.predict(stream)
        for cuts in ((),(1,2,3),(1,3)):
            self.assertAlmostEqual(score_state(p,cuts)['log_numerator'],math.log(float(exact_weight(SegmentOracle(old_model()),stream,cuts))),12)
    def test_count_not_prediction_input(self):
        self.assertEqual(tuple(inspect.signature(CountFreeGraph.predict).parameters),('self','stream'))
        graph=CountFreeGraph(old_model());stream=tuple('ayqay');p=graph.predict(stream);before=json.dumps(p,sort_keys=True)
        for cuts in masks(len(stream)):score_state(p,cuts)
        self.assertEqual(before,json.dumps(p,sort_keys=True));self.assertEqual(p,graph.predict(stream))
        mutated=old_model();mutated['held_word_count']=1000;self.assertEqual(p,CountFreeGraph(mutated).predict(stream))
    def test_independent_gap_normalization_and_count(self):
        ps=[F(1,5),F(2,3),F(1,4)];prediction=predict_gaps(list(map(float,ps)));mass=0.
        for cuts in masks(4):mass+=math.exp(score_gaps(prediction,cuts)['log_probability'])
        self.assertAlmostEqual(mass,1,14);self.assertAlmostEqual(prediction['expected_words'],float(1+sum(ps)),14)
    def test_refusals(self):
        graph=CountFreeGraph(old_model())
        for stream in ((),('outside',)):
            with self.assertRaises(ValueError):graph.predict(stream)
        for cuts in ((0,),(2,),(1,1)):
            with self.assertRaises(ValueError):score_state(graph.predict(tuple('aq')),cuts)
        bad=old_model();bad['fit_source_indices']=[]
        with self.assertRaises(ValueError):CountFreeGraph(bad)
        with self.assertRaises(ValueError):predict_gaps([1.])
    def test_group_joint_scores_and_bootstrap(self):
        from src.statistics.count_free_evaluation import summarize
        from tools.audit_E1122 import summary_scores,close
        rows=[dict(group=g,fold=i,n_gaps=10,evaluation={'GAP4_FREE':dict(bits=4.,brier_sum=2.,count_squared_error=2.,count_bias=1.),'STATE_FREE':dict(bits=2.,brier_sum=1.,count_squared_error=1.,count_bias=0.)}) for i,g in enumerate(('a','b','c'))]
        s=summarize(rows);close(s,summary_scores(rows));self.assertAlmostEqual(s['gain']['equal_group'],.2);self.assertAlmostEqual(s['gain']['low'],.2)
        self.assertTrue(s['primary'] and s['marginal_calibration'] and s['count_calibration'])
if __name__=='__main__':unittest.main()
