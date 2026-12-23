import unittest,itertools,random,math
from fractions import Fraction as F
import numpy as np
from src.statistics.word_class_sequence import WordClassSequence,forward_backward,context_index
from src.statistics.productive_q_words import ProductiveQ,GenerationCensor
from src.statistics.word_class_evaluation import summarize
from tools.E1118_state_oracle import ScalarState,recurse

def seq(words=(0,1,0),contexts=(0,2,4),base=(.3,.4,.3),q=(False,True,False)):
    return dict(word_ids=list(words),contexts=list(contexts),base=list(base),q_flags=list(q))

class StateTests(unittest.TestCase):
    def test_exact_paths(self):
        e=[[F(2,3),F(1,5)],[F(1,4),F(3,5)],[F(2,7),F(1,2)]];pi=[F(1,3),F(2,3)];a=[[F(3,4),F(1,4)],[F(1,5),F(4,5)]]
        paths={}
        for states in itertools.product(range(2),repeat=3):
            p=pi[states[0]]*e[0][states[0]]
            for t in range(1,3):p*=a[states[t-1]][states[t]]*e[t][states[t]]
            paths[states]=p
        z=sum(paths.values());fb=forward_backward(e,pi,a);scalar=recurse(e,pi,a)
        self.assertAlmostEqual(math.exp(-fb['nll']),float(z),14)
        for t in range(3):
            for s in range(2):self.assertAlmostEqual(fb['gamma'][t,s],float(sum(p for states,p in paths.items() if states[t]==s)/z),14)
        for t in range(2):
            for i in range(2):
                for j in range(2):self.assertAlmostEqual(fb['xi'][t,i,j],float(sum(p for states,p in paths.items() if states[t:t+2]==(i,j))/z),14)
        for key in ('alpha','beta','gamma','xi','scales','nll'):np.testing.assert_allclose(fb[key],np.array(scalar[key],dtype=float),rtol=1e-13,atol=1e-13)
    def test_empty_and_single(self):
        fb=forward_backward(np.empty((0,2)),[.5,.5],[[.5,.5],[.5,.5]])
        self.assertEqual(fb['nll'],0)
        one=forward_backward([[.2,.3]],[.5,.5],[[.5,.5],[.5,.5]])
        self.assertEqual(one['xi'].shape,(0,2,2));np.testing.assert_allclose(one['gamma'][0],[.4,.6])
    def test_scalar_all_updates_and_snapshots(self):
        sequences=[seq(),seq((1,0),(1,5),(.4,.3),(True,False)),seq((),(),(),())]
        for kind in ('IID2','CHAIN2'):
            m=WordClassSequence([('a',),('q',)],kind);oracle=ScalarState(m.vocabulary,kind);m.initialize(sequences);oracle.initialize(sequences)
            for step in range(21):
                a=m.snapshot();b=oracle.snapshot()
                for key in ('pi_start','pi_body','transition','totals'):np.testing.assert_allclose(a[key],b[key],atol=1e-13,rtol=1e-13)
                for x,y in zip(a['counts'],b['counts']):np.testing.assert_allclose(x['entries'],y['entries'],atol=1e-13,rtol=1e-13)
                for s in sequences:
                    for x,y in zip(m.predict(s),oracle.predict(s)):
                        for key in x:np.testing.assert_allclose(x[key],y[key],atol=1e-13,rtol=1e-13)
                restored=WordClassSequence.restore(m.vocabulary,a);self.assertEqual(restored.snapshot(),a)
                if step<20:m.step(sequences);oracle.step(sequences)
    def test_one_update_manual_expected_counts(self):
        m=WordClassSequence([('a',),('q',)],'CHAIN2');s=seq();m.initialize([s]);fb=forward_backward(m.emissions(s),m.pi_start,m.transition)
        expected=np.zeros_like(m.counts)
        for t,(w,c) in enumerate(zip(s['word_ids'],s['contexts'])):expected[:,c,w]+=fb['gamma'][t]
        m.step([s]);np.testing.assert_allclose(m.counts,expected,atol=1e-14)
        np.testing.assert_allclose(m.pi_start,(fb['gamma'][0]+.5)/2)
        xis=fb['xi'].sum(axis=0);np.testing.assert_allclose(m.transition,(xis+.5)/(xis.sum(axis=1)[:,None]+1))
    def test_iid_reduction_and_no_future_filtering(self):
        m=WordClassSequence([('a',),('q',)],'IID2');m.initialize([seq()]);pred=m.predict(seq())
        np.testing.assert_allclose(pred[1]['state_prior'],m.pi_body)
        np.testing.assert_allclose(pred[2]['state_prior'],m.pi_body)
        changed=seq((0,0,1));self.assertEqual(m.predict(changed)[0],pred[0])
        m.kind='CHAIN2';m.transition=np.array([[.95,.05],[.05,.95]])
        prior=m.predict(seq())[0]['state_posterior'];posterior=forward_backward(m.emissions(seq()),m.pi_start,m.transition)['gamma'][0]
        self.assertGreater(max(abs(np.array(prior)-posterior)),.001)
    def test_proper_mixture_and_empty_context(self):
        m=WordClassSequence([('a',),('q',)],'CHAIN2');s=seq((0,1),(0,0),(.3,.7),(False,True))
        np.testing.assert_allclose(m.emissions(s),[[.3,.3],[.7,.7]])
        m.counts[0,0]=[3,7];m.update_totals();np.testing.assert_allclose(m.emissions(s).sum(axis=0),[1,1])
        self.assertEqual(context_index('LAST','y','y'),5)
    def test_support_refusal(self):
        m=WordClassSequence([('a',)],'CHAIN2')
        with self.assertRaises(ValueError):m.emissions(seq((0,),(0,),(0.,),(False,)))
        p=ProductiveQ([dict(word=('a',),role='SECOND',previous_end='y')],('a','q','y'))
        with self.assertRaises(ValueError):p.probabilities(('outside',),'SECOND','y')
    def test_snapshot_isolation(self):
        m=WordClassSequence([('a',),('q',)],'CHAIN2');m.initialize([seq()]);snap=m.snapshot();rest=WordClassSequence.restore(m.vocabulary,snap)
        m.step([seq()]);self.assertEqual(rest.snapshot(),snap)
    def test_sampling_and_censor(self):
        m=WordClassSequence([('a',),('q',)],'CHAIN2');oracle=ScalarState(m.vocabulary,'CHAIN2');m.initialize([seq()]);oracle.initialize([seq()])
        a=random.Random(1118);b=random.Random(1118)
        for i in range(1000):self.assertEqual(m.draw_word(i%2,i%6,a,lambda rng,cap:('base',)),oracle.draw_word(i%2,i%6,b,lambda rng,cap:('base',)))
        class Fixed:
            def random(self):return 0.
        m=WordClassSequence([tuple('long')],'CHAIN2');m.counts[0,0,0]=1;m.update_totals()
        with self.assertRaises(GenerationCensor) as cm:m.draw_word(0,0,Fixed(),None,2)
        self.assertEqual(cm.exception.stage,'CLASS_EMPIRICAL');self.assertEqual(cm.exception.prefix,('l','o'))
        def censored(rng,cap):raise GenerationCensor(('x',),'x')
        with self.assertRaises(GenerationCensor) as cm:m.draw_word(1,1,Fixed(),censored,2)
        self.assertEqual(cm.exception.stage,'CLASS_PRIOR_UNSPECIFIED')
    def test_persistent_teacher_and_identity(self):
        # Exact teacher sequence distribution; expected cross entropy is minimized by its actual transition.
        a=[[.95,.05],[.05,.95]];iid=[[.5,.5],[.5,.5]];pi=[.5,.5];gain=0.
        for words in itertools.product(range(2),repeat=4):
            e=[[.9 if w==s else .1 for s in range(2)] for w in words]
            x=recurse(e,pi,a);y=recurse(e,pi,iid);p=math.exp(-x['nll']);gain+=p*(y['nll']-x['nll'])/math.log(2)
            common=[[.4,.4] if w else [.6,.6] for w in words]
            self.assertAlmostEqual(recurse(common,pi,a)['nll'],recurse(common,pi,iid)['nll'],13)
        self.assertGreater(gain,.3)
    def test_group_bootstrap(self):
        rows=[dict(group=g,fold=i,p=dict(BASE='1/4',IID2=.25,CHAIN2=.5)) for i,g in enumerate(('a','b','c'))]
        s=summarize(rows)
        for name in ('chain_over_iid','chain_over_base'):
            self.assertEqual(s['gains'][name],dict(equal_group=1.,token=1.,low=1.,high=1.))
        from tools.audit_E1118 import scores,check
        check(s,scores(rows))
    def test_generation_diagnostic_and_source_sequence(self):
        from tools.audit_E1118 import diagnostics,check
        from src.statistics.productive_q_evaluation import generation_metrics
        from tools.run_E1118 import sequence
        lines=[dict(locus='synthetic',group='g',first_supplied=('y',),generated_words=[('q','a'),('a','y')],censor=None)]
        native={'g':[('q','a'),('a','y')]}
        check(diagnostics(lines,'q','y',native),generation_metrics(lines,'q','y',native))
        line=dict(source_index=0,locus='synthetic',page='synthetic',group='g',fold=0,words=[('y',),('q','a'),('a','y')])
        base=ProductiveQ([dict(word=('q','a'),role='SECOND',previous_end='y'),dict(word=('a','y'),role='LAST',previous_end='a')],('a','q','y'))
        s=sequence(line,{('q','a'):0,('a','y'):1},base,'q','y')
        self.assertEqual(s['contexts'],[1,4]);self.assertEqual(s['word_ids'],[0,1]);self.assertEqual(s['q_flags'],[True,False])
        self.assertEqual(s['base_exact'],[str(base.probabilities(('q','a'),'SECOND','y')['RAW_QY']),str(base.probabilities(('a','y'),'LAST','a')['RAW_QY'])])

if __name__=='__main__':unittest.main()
