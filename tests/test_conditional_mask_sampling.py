import unittest,itertools,random,math,inspect
from fractions import Fraction as F
from src.statistics.conditional_mask_sampling import BinaryCountBridge,gap_potentials,MaskCensor
from tools.E1136_mask_oracle import ContextMaskOracle,GapMaskOracle
from src.statistics.continuous_line import ContinuousLine,render
class ConditionalMaskTests(unittest.TestCase):
    def test_train_only_binding_and_exact_group_totals(self):
        from tools.E1136_inputs import verify,fixed_totals
        for p in ('results/E1111/v1/ZL_EVA/occurrences.jsonl.gz','results/E1135/v1/ZL_EVA_counts.json.gz','results/E030/v1/records.jsonl.gz','data/images/fake.jpg'):
            with self.assertRaises(ValueError):verify(dict(bindings={p:'notread'}))
        a=dict(groups=[dict(group='g',lines=2,words=6,glyphs=20,all_pairs=9)]);fixed_totals(a,a)
        for k in ('lines','words','glyphs','all_pairs'):
            b=dict(groups=[dict(a['groups'][0])]);b['groups'][0][k]+=1
            with self.assertRaises(ValueError):fixed_totals(a,b)
    def test_every_tiny_mask_allcounts_exact_normalization(self):
        for n in range(0,7):
            mats=[[[F(1+i,5+i),F(2,5+i)],[F(3,7+i),F(4+i,7+i)]] for i in range(n)];terminal=[F(1,3),F(2,5)]
            for q in range(n+1):
                b=BinaryCountBridge([[[math.log(float(v)) for v in row] for row in m] for m in mats],[math.log(float(v)) for v in terminal],q);masks=[]
                for cuts in itertools.combinations(range(1,n+1),q):
                    prev=1;p=F(1)
                    for i,m in enumerate(mats,1):c=int(i in cuts);p*=m[prev][c];prev=c
                    p*=terminal[prev];masks.append((cuts,p))
                z=sum(p for _,p in masks);self.assertAlmostEqual(sum(math.exp(b.mask_log_probability(list(c))) for c,_ in masks),1,places=12)
                for c,p in masks:self.assertAlmostEqual(b.mask_log_probability(list(c)),math.log(float(p/z)),places=11)
    def test_independent_original_context_and_gap_replay(self):
        law=ContinuousLine(['ab ba a','b a bb','a b ab'],('a','b'));s=tuple('abbabaab');pred=law.predict_mask(s)
        for q in (0,2,len(s)-1):
            b=BinaryCountBridge(pred['potentials'],pred['terminal_logs'],q);o=ContextMaskOracle(law.lm.snapshot(),s,q);r=random.Random(1136);rr=random.Random(1136)
            for _ in range(40):
                x=b.sample(r);y=o.sample(rr);self.assertEqual(x['cuts'],y['cuts']);self.assertAlmostEqual(x['conditional_log_probability'],y['conditional_log_probability'],places=11);self.assertAlmostEqual(x['conditional_log_probability'],o.direct(x['cuts']),places=11);self.assertEqual(len(''.join(render(s,x['cuts'])).split(' ')),q+1)
        ps=[.1,.9,.2,.7,.01];m,t=gap_potentials(ps);b=BinaryCountBridge(m,t,2);o=GapMaskOracle(ps,2);r=random.Random(7);rr=random.Random(7)
        for _ in range(50):x=b.sample(r);y=o.sample(rr);self.assertEqual(x['cuts'],y['cuts']);self.assertAlmostEqual(x['conditional_log_probability'],y['conditional_log_probability'],places=11)
    def test_rare_logs_forced_count_and_noninput(self):
        b=BinaryCountBridge([[[-900.,-901.],[-903.,-905.]]]*8,[-800.,-805.],3);r=random.Random(9)
        for _ in range(10):x=b.sample(r);self.assertEqual(len(x['cuts']),3);self.assertLess(x['trace_residual'],1e-9)
        for q in (0,8):self.assertAlmostEqual(BinaryCountBridge([[[-2.,-3.],[-4.,-5.]]]*8,[-2.,-3.],q).sample(r)['conditional_log_probability'],0,places=12)
        self.assertNotIn('cuts',inspect.signature(BinaryCountBridge.__init__).parameters)
    def test_support_shape_and_hard_event_cap(self):
        for q in (-1,2,True):
            with self.assertRaises(ValueError):BinaryCountBridge([[[0.,0.],[0.,0.]]],[0.,0.],q)
        with self.assertRaises(ValueError):BinaryCountBridge([[[math.nan,0.],[0.,0.]]],[0.,0.],1)
        with self.assertRaises(MaskCensor):BinaryCountBridge([[[0.,0.],[0.,0.]]]*4096,[0.,0.],0)
    def test_collision_and_original_denominator_glyph_conservation(self):
        from src.statistics.cross_line_collision import cohort
        a=cohort({'g':['a b c','a b c'],'singleton':['x y z']});b=cohort({'g':['ab b c','x y za'],'singleton':['x y z']});self.assertEqual(a['groups'][0]['all_pairs'],b['groups'][0]['all_pairs']);self.assertGreater(a['C'],b['C']);self.assertEqual(a['single_line_groups'],1)
        s=tuple('abbabaab');m,t=gap_potentials([.3]*7);b=BinaryCountBridge(m,t,2)
        for seed in range(10):
            x=b.sample(random.Random(seed));line=''.join(render(s,x['cuts']));self.assertEqual(line.replace(' ',''),''.join(s));self.assertEqual(len(line.split(' ')),3)
if __name__=='__main__':unittest.main()
