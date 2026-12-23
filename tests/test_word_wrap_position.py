import unittest,itertools,copy
from fractions import Fraction as F
import numpy as np
from src.statistics.word_wrap_position import generate,width,seeds,decision
from src.statistics.free_positional_adequacy import position

class Stream:
    def __init__(self,words):self.words=iter(words)
    def sample(self,rng,k):assert k==1;return dict(line=next(self.words),k=1,conditional_log_probability=-1.)

class WrapTests(unittest.TestCase):
    def test_exactfit_carry_short_and_oversize_no_rewrite(self):
        words=['xxxxxxxx','a','b','c','dd','e','f','gg'];rng=np.random.Generator(np.random.PCG64(1));x=generate(Stream(words),rng,[{'i':1}],5,'WORD_WRAP');self.assertEqual([r['line'] for r in x['short']],['xxxxxxxx']);self.assertEqual(x['kept'][0]['line'],'a b c');self.assertEqual(x['proposals'][x['terminal_pending']]['line'],'dd');self.assertEqual(x['kept'][0]['stop'],x['terminal_pending'])
        trace={}
        with self.assertRaisesRegex(ArithmeticError,'emitted line cap'):generate(Stream(itertools.repeat('long')),rng,[{}],3,'WORD_WRAP',trace=trace)
        self.assertGreaterEqual(len(trace['short']),20);self.assertTrue(trace['proposals'])

    def test_finite_wrap_length_selection_and_iid_zero(self):
        # Exact two-state pending-word chain, all finite overflow trajectories.
        lengths=(1,3);W=9;transition=[[F(0),F(0)] for _ in lengths];reward=[F(0),F(0)];eligible=[F(0),F(0)]
        def visit(state,line,size,p):
            for j,l in enumerate(lengths):
                q=p/2
                if size+1+l<=W:visit(state,line+[l],size+1+l,q)
                else:
                    transition[state][j]+=q
                    if len(line)>=3:eligible[state]+=q;reward[state]+=q*(line[0]-F(sum(line[1:-1]),len(line)-2))
        for i,l in enumerate(lengths):visit(i,[l],l,F(1))
        self.assertEqual([sum(row) for row in transition],[1,1]);pi=[transition[1][0]/(transition[0][1]+transition[1][0]),transition[0][1]/(transition[0][1]+transition[1][0])];D=sum(p*r for p,r in zip(pi,reward))/sum(p*e for p,e in zip(pi,eligible));self.assertGreater(D,0)
        self.assertEqual(sum((F(xs[0])-F(sum(xs[1:-1]),len(xs)-2)) for xs in itertools.product(lengths,repeat=3)),0)

    def test_shared_prefix_count_state_and_seed_separation(self):
        from src.statistics.word_budget_sampling import fixture_arrays
        engine=fixture_arrays();ids=[{'i':0},{'i':1}];a=generate(engine,np.random.Generator(np.random.PCG64(3)),ids,20,'AMOUNT_CUT',[3,5]);b=generate(engine,np.random.Generator(np.random.PCG64(3)),ids,20,'WORD_WRAP');n=min(len(a['proposals']),len(b['proposals']));self.assertEqual(a['proposals'][:n],b['proposals'][:n]);self.assertEqual(len(b['kept']),2)
        ss=[s for vi,f,r,g in itertools.product(range(2),range(5),range(39),range(45)) for s in seeds(vi,f,r,g)];self.assertEqual(len(ss),len(set(ss)))

    def test_fit_width_isolation_and_closed_sources(self):
        from tools.E1145_io import allowed
        fit=[dict(original_line='a b c',source_index=0),dict(original_line='aa b c',source_index=1)];x=width(fit);self.assertEqual((x['W'],x['length_sum'],x['fit_lines']),(6,11,2))
        for p in ('results/E1142/v1/ZL_EVA/fold0/fit.json.gz','results/E1143/v1/a','results/E007/v1/metadata_loci.jsonl.gz','data/raw/a','../results/E1122/a'):self.assertFalse(allowed(p),p)

    def test_opposed_positional_joint_criteria(self):
        c=dict(WORD_WRAP={'flag':'NOT_FLAGGED_BY_THIS_CHECK','D':dict(observed=.5,median=.5,low=.4,high=.6)},AMOUNT_CUT={'flag':'UNDER','D':dict(median=0.)})
        self.assertEqual(decision([c,c]),'WORD_WRAP_POSITIONAL_CRITERION_MET');b=copy.deepcopy(c);b['WORD_WRAP']['D']['median']=.2;self.assertEqual(decision([b,c]),'WORD_WRAP_POSITIONAL_CRITERION_NOT_MET');b=copy.deepcopy(c);b['AMOUNT_CUT']['flag']='NOT_FLAGGED_BY_THIS_CHECK';self.assertEqual(decision([b,c]),'WORD_WRAP_POSITIONAL_CRITERION_NOT_MET')
