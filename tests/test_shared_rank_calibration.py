import unittest,math,itertools
from fractions import Fraction as F
from src.statistics.shared_rank_calibration import cells,score
from tools.E1158_oracle import score as oracle

class SharedRankTests(unittest.TestCase):
    priors=['1/5','2/5','1/2','3/5','4/5']
    def density(self,events,shared=True):
        # Invented count and shape channels; J affects counts, C affects shapes.
        def q(event,j,c):
            k,s=event;pk=F(j+1,7);pa=F(j+1,8) if c else F(7-j,8)
            return (pk if k else 1-pk)*(pa if s else 1-pa)
        if shared:return sum(w*math.prod(sum(q(e,j,c) for j,c in enumerate(cs))/5 for e in events) for w,cs in cells(self.priors))
        return math.prod(sum(F(p)*q(e,j,True)+(1-F(p))*q(e,j,False) for j,p in enumerate(self.priors))/5 for e in events)
    def test_exact_normalization_and_leaf_marginals(self):
        events=list(itertools.product((0,1),repeat=2))
        for shared in (True,False):self.assertEqual(sum(self.density(es,shared) for es in itertools.product(events,repeat=2)),1)
        for e in events:self.assertEqual(sum(self.density([e,e2]) for e2 in events),self.density([e],False))
    def test_full_count_vector_law_unchanged(self):
        for ks in itertools.product((0,1),repeat=2):
            a=sum(self.density(list(zip(ks,ss)),True) for ss in itertools.product((0,1),repeat=2));b=sum(self.density(list(zip(ks,ss)),False) for ss in itertools.product((0,1),repeat=2));self.assertEqual(a,b)
    def test_global_J_would_change_count_law(self):
        means=[F(j+1,7) for j in range(5)];self.assertNotEqual(sum(x*x for x in means)/5,(sum(means)/5)**2)
    def group(self,name,flip=False,equal=False):
        return dict(group=name,observed_words=10,fold_class_log_probabilities=[dict(A=-2.-j,B=(-2.-j if equal else -12.+j)) if not flip else dict(A=-12.+j,B=-2.-j) for j in range(5)])
    def test_singleton_equal_components_and_equal_priors(self):
        self.assertAlmostEqual(score([self.group('x')],self.priors)['gain_bits'],0,places=12)
        self.assertAlmostEqual(score([self.group('x',equal=True),self.group('y',equal=True)],self.priors)['gain_bits'],0,places=12)
        self.assertEqual(len(cells(['2/5']*5)),2)
    def test_exact_intervals_and_mixed_predictions(self):
        cs=cells(self.priors);self.assertEqual(sum(w for w,_ in cs),1);self.assertEqual(len(cs),6)
        self.assertLess(score([self.group('x'),self.group('y')],self.priors)['gain_bits'],0)
        self.assertGreater(score([self.group('x'),self.group('y',flip=True)],self.priors)['gain_bits'],0)
    def test_independent_scalar_oracle(self):
        for gs in ([self.group('x')],[self.group('x'),self.group('y',flip=True)],[self.group('x'),self.group('y')]):
            a=score(gs,self.priors);b=oracle(gs,self.priors)
            for k in ('gain_bits','pooled_bits_per_word','group_log_probability','cohort_log_probability'):self.assertAlmostEqual(a[k],b[k],places=12)
    def test_count_mass_inside_J(self):
        gs=[self.group('x'),self.group('y',flip=True)];a=score(gs,self.priors)['gain_bits']
        for g in gs:
            for j,v in enumerate(g['fold_class_log_probabilities']):
                for c in ('A','B'):v[c]-=j*3
        self.assertGreater(abs(a-score(gs,self.priors)['gain_bits']),.01)
    def test_decision_boundaries(self):
        from src.statistics.cohort_shape_calibration import decision
        row=lambda p,lo,hi:dict(point=dict(pooled_bits_per_word=p),range=dict(low=lo,high=hi))
        self.assertEqual(decision([row(.02,.001,.03)]*2),'LEAF_SPECIFIC_SHAPE_INFORMATION_BEYOND_COHORT')
        self.assertEqual(decision([row(0,-.02,.009)]*2),'COHORT_CALIBRATION_SUFFICIENT_AT_MARGIN')
        self.assertEqual(decision([row(.01,0,.02)]*2),'UNRESOLVED_LEAF_VS_COHORT_SHAPE')
