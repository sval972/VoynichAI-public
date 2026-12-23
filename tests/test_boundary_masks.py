import unittest,itertools,math
from fractions import Fraction as F
import numpy as np
from src.statistics.boundary_masks import GraphicGaps,WordMaskLaw,gap_context,gap_weights,partition,evaluate_mask,stream_cuts
from src.statistics.boundary_mask_evaluation import summarize
from tools.E1112_word_oracle import OraclePrior
from tools.audit_E1112 import prior_snapshot

def all_masks(n,k):return list(itertools.combinations(range(1,n),k-1))
def exact(weights,k):
    n=len(weights);rows=[]
    for cuts in all_masks(n,k):
        boundaries=(0,*cuts,n);w=F(1)
        for j,i in zip(boundaries,boundaries[1:]):w*=weights[j][i-j-1]
        rows.append((cuts,w))
    z=sum(w for _,w in rows)
    return z,{cuts:w/z for cuts,w in rows}
def word_fractions(model,stream):
    snap=model.snapshot();oracle=OraclePrior(snap['prior'],snap['q']);mass=oracle.mass('ALL',True);out=[]
    for j in range(len(stream)):
        row=[]
        for i in range(j+1,len(stream)+1):
            word=stream[j:i];p=oracle.probability(word,'ALL')
            if j:
                b=stream[j-1]==snap['y'];a=F(snap['adjusted_q'][str(b)]);p*=a/mass if word[0]==snap['q'] else (1-a)/(1-mass)
            row.append(p)
        out.append(row)
    return out

class MaskTests(unittest.TestCase):
    def test_exhaustive_partition_mask_and_marginals(self):
        for n in range(1,8):
            weights=[[F(i+j+2,i+j+5) for i in range(n-j)] for j in range(n)]
            logs=[[math.log(float(p)) for p in row] for row in weights]
            for k in range(1,n+1):
                z,ps=exact(weights,k);s=partition(logs,k);self.assertAlmostEqual(s['log_partition'],math.log(float(z)),12)
                self.assertAlmostEqual(sum(ps.values()),1,14)
                for i,p in enumerate(s['marginals'],1):self.assertAlmostEqual(p,float(sum(v for cuts,v in ps.items() if i in cuts)),12)
                self.assertAlmostEqual(sum(s['marginals']),k-1,12)
                for cuts,p in ps.items():
                    r=evaluate_mask(logs,cuts);self.assertAlmostEqual(r['log_probability'],math.log(float(p)),12)
                    self.assertAlmostEqual(r['brier_sum'],sum((s['marginals'][i-1]-int(i in cuts))**2 for i in range(1,n)),12)
                    from tools.E1120_mask_oracle import evaluate
                    oracle=evaluate(logs,cuts)
                    for key in r:np.testing.assert_allclose(r[key],oracle[key],atol=1e-12,rtol=0)
    def test_gap_weights_account_each_cut_once(self):
        probabilities=[F(1,5),F(2,3),F(1,4),F(4,5)]
        logs=gap_weights([float(p) for p in probabilities]);n=5
        for k in range(1,6):
            probs={}
            for cuts in all_masks(n,k):
                p=F(1)
                for i,g in enumerate(probabilities,1):p*=g if i in cuts else 1-g
                probs[cuts]=p
            z=sum(probs.values())
            for cuts,p in probs.items():self.assertAlmostEqual(evaluate_mask(logs,cuts)['log_probability'],math.log(float(p/z)),12)
    def test_context_and_backoff_counts(self):
        lines=[[tuple('ay'),tuple('qa')],[tuple('a'),tuple('yq')]];g=GraphicGaps(lines)
        self.assertEqual(stream_cuts(lines[0]),(tuple('ayqa'),(2,)))
        self.assertEqual(gap_context(tuple('ayqa'),1),('<BOS>','a','y','q'))
        self.assertEqual(gap_context(tuple('ayqa'),3),('y','q','a','<EOS>'))
        self.assertEqual(g.total[True],2);self.assertEqual(sum(g.total.values()),5)
        for context in [('new','a','b','new'),gap_context(tuple('ayqa'),2)]:self.assertTrue(0<g.probability(context)<1)
        p=F(2*g.total[True]+1,2*sum(g.total.values())+2);self.assertEqual(g.probability(('new','u','v','new')),p)
    def test_word_law_and_exact_prior_counts(self):
        lines=[[tuple('y'),tuple('qa')],[tuple('ay'),tuple('qa')],[tuple('q'),tuple('a')]]
        model=WordMaskLaw(lines,tuple('aqy'));stream=tuple('ayqa')
        rebuilt=prior_snapshot([(w,'ALL') for line in lines for w in line],tuple('aqy'),None)
        self.assertEqual(model.snapshot()['prior'],dict(lm={**rebuilt['lm'],'alphabet':tuple(rebuilt['lm']['alphabet']),
            'c2':[dict(r,context=tuple(r['context'])) for r in rebuilt['lm']['c2']]},words=[dict(r,entries=[[tuple(w),n] for w,n in r['entries']]) for r in rebuilt['words']]))
        weights=word_fractions(model,stream);logs=model.weights(stream)
        for a,b in zip(logs,weights):np.testing.assert_allclose(a,[math.log(float(p)) for p in b],atol=1e-12,rtol=0)
        for k in range(1,5):
            z,ps=exact(weights,k)
            for cuts,p in ps.items():self.assertAlmostEqual(evaluate_mask(logs,cuts)['log_probability'],math.log(float(p)),12)
        from collections import defaultdict,Counter
        from tools.E1120_mask_oracle import WordOracle,gap_counts,gap_probabilities,graphic_weights
        qcounts=defaultdict(Counter)
        for line in lines:
            for a,b in zip(line,line[1:]):qcounts[a[-1]=='y'][b[0]=='q']+=1
        independent=WordOracle(rebuilt,qcounts).weights(stream)
        for a,b in zip(logs,independent):np.testing.assert_allclose(a,b,atol=1e-12,rtol=0)
        gap=GraphicGaps(lines);counts=gap_counts(lines)
        self.assertEqual(gap.snapshot(),counts);ps=gap.probabilities(stream);np.testing.assert_allclose(ps,gap_probabilities(counts,stream),atol=0,rtol=0)
        for a,b in zip(gap_weights(ps),graphic_weights(ps)):np.testing.assert_allclose(a,b,atol=1e-12,rtol=0)
    def test_q_reweighting_and_proper_empty_backoff(self):
        model=WordMaskLaw([[tuple('a'),tuple('a')]],tuple('aqy'));self.assertEqual(model.adjusted[True],model.mass)
        for b in (False,True):
            p=model.adjusted[b];self.assertEqual(model.mass*p/model.mass+(1-model.mass)*(1-p)/(1-model.mass),1)
        self.assertTrue(all(math.isfinite(v) for row in model.weights(tuple('qqyy')) for v in row))
    def test_support_and_count_refusals(self):
        for k in (0,3):
            with self.assertRaises(ValueError):partition([[0.,0.],[0.]],k)
        for cuts in ((0,),(2,),(1,1)):
            with self.assertRaises(ValueError):evaluate_mask([[0.,0.],[0.]],cuts)
        with self.assertRaises(ValueError):stream_cuts([()])
        m=WordMaskLaw([[('a',)]],tuple('aqy'))
        with self.assertRaises(ValueError):m.weights(('outside',))
        with self.assertRaises(ValueError):gap_weights([1.])
    def test_underflow_and_singleton(self):
        s=evaluate_mask([[-10000.,-20000.,-30000.],[-10000.,-20000.],[-10000.]],(1,))
        self.assertAlmostEqual(s['log_probability'],-math.log(2),10);self.assertAlmostEqual(sum(s['marginals']),1,10)
        one=evaluate_mask([[-10000.]],());self.assertEqual(one['log_probability'],0);self.assertEqual(one['brier_sum'],0)
    def test_teacher_directions(self):
        lines=[[tuple('yqa'),tuple('ayq')]]*10+[[tuple('y'),tuple('qaa'),tuple('yq')]]
        word=WordMaskLaw(lines,tuple('aqy'));s=tuple('yqaayq');k=3;exactword=word_fractions(word,s);_,pw=exact(exactword,k)
        pg0=[F(1,4),F(1,4),F(3,4),F(1,4),F(1,4)];masks=all_masks(len(s),k);raw={}
        for cuts in masks:
            p=F(1)
            for i,g in enumerate(pg0,1):p*=g if i in cuts else 1-g
            raw[cuts]=p
        z=sum(raw.values());pg={cuts:p/z for cuts,p in raw.items()}
        gain_word=sum(float(p)*math.log2(float(p/pg[cuts])) for cuts,p in pw.items())
        gain_gap=sum(float(p)*math.log2(float(p/pw[cuts])) for cuts,p in pg.items())
        self.assertGreater(gain_word,.01);self.assertGreater(gain_gap,.01)
    def test_group_scoring_and_isolation(self):
        rows=[dict(group=g,fold=i,n_gaps=10,evaluation={'GAP4':dict(bits=3.,brier_sum=2.),'WORD_QY':dict(bits=2.,brier_sum=1.)}) for i,g in enumerate(('a','b','c'))]
        s=summarize(rows);self.assertAlmostEqual(s['gain']['equal_group'],.1);self.assertAlmostEqual(s['gain']['low'],.1);self.assertTrue(s['primary'] and s['calibration'])
        from tools.audit_E1120 import check_scores,close
        close(s,check_scores(rows))
        rows.append(dict(rows[0],fold=2))
        with self.assertRaises(ValueError):summarize(rows)
    def test_original_membership_and_fold_isolation(self):
        from src.statistics.boundary_masks import prepare_lines
        records=[(i,dict(view='ZL|strict-v1',split='train',folio_group=g,page=g+'r',locus_id=g+'r.1',tokens=['a','q','y'])) for i,g in enumerate(('f1','f2'))]
        split={g:dict(split='train',pages=[g+'r']) for g in ('f1','f2')};folds={'f1':0,'f2':1};members=['f1r.1','f2r.1']
        lines=prepare_lines(records,'ZL|strict-v1',split,folds,members,tuple('aqy'))
        self.assertFalse({r['group'] for r in lines if r['fold']==0}&{r['group'] for r in lines if r['fold']!=0})
        with self.assertRaises(ValueError):prepare_lines(records+records[:1],'ZL|strict-v1',split,folds,members,tuple('aqy'))
        with self.assertRaises(ValueError):prepare_lines(records,'ZL|strict-v1',split,folds,members[:1],tuple('aqy'))
        records[0][1]['split']='val'
        with self.assertRaises(ValueError):prepare_lines(records,'ZL|strict-v1',split,folds,members,tuple('aqy'))

if __name__=='__main__':unittest.main()
