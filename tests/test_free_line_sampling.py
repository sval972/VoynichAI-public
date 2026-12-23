import unittest,random,inspect,itertools,math
from fractions import Fraction as F
from collections import Counter
from src.statistics.productive_q_words import START,EOS
from src.statistics.continuous_line import ContinuousLine
from src.statistics.boundary_masks import WordMaskLaw
from src.statistics.count_free_gaps import CountFreeGraph,score_state
from src.statistics.free_line_sampling import ContinuousGenerator,ResetGenerator,accepted,LineCensor
from src.statistics.cross_line_collision import statistics,cohort,comparison,both_views
from tools.E1126_sampling_oracle import OracleContinuous,OracleReset,accepted_oracle,OracleLineCensor
from tools.E1126_collision_oracle import independent_statistics,independent_cohort,independent_comparison
from tools.E1124_inputs import partition

def fixture():
    lines=[[tuple('ay'),tuple('qa'),tuple('y')],[tuple('a'),tuple('qy')],[tuple('qa'),tuple('ya'),tuple('q')]]
    old=dict(word=WordMaskLaw(lines,tuple('aqy')).snapshot(),fit_source_indices=[0,1,2]);graph=CountFreeGraph(old)
    return old['word']['prior']['lm'],str(graph.rho),{str(k):str(v) for k,v in graph.law.targets.items()},graph
def continuous():return ContinuousLine([tuple(s) for s in ('ay qa y','a qy','qa ya q')],tuple('aqy'))
class SamplingTests(unittest.TestCase):
    def test_exact_first_and_complete_reset_probability(self):
        snap,rho,targets,graph=fixture();g=ResetGenerator(snap,rho,targets)
        for key,(us,ps) in g.first.items():self.assertEqual(sum(ps),1);self.assertEqual(sum(p for u,p in zip(us,ps) if u=='q'),F(targets[key]))
        rng=random.Random(37)
        for _ in range(50):
            line=g.attempt(rng);words=line.split(' ');stream=tuple(''.join(words));cuts=[];pos=0;p=F(rho)*(1-F(rho))**(len(words)-1)
            for wi,word in enumerate(words):
                key='None' if wi==0 else str(words[wi-1][-1]=='y');us,ps=g.first[key];p*=ps[us.index(word[0])];context=(START,word[0])
                for u in (*word[1:],EOS):p*=g.lm.row('ALL',context)[g.lm.options.index(u)];context=(context[-1],u)
                pos+=len(word)
                if wi<len(words)-1:cuts.append(pos)
            self.assertAlmostEqual(math.log(float(p)),score_state(graph.predict(stream),cuts)['log_numerator'],10)
    def test_both_seeded_full_attempt_and_rejection_replays(self):
        c=continuous();snap,rho,targets,_=fixture()
        for producer,oracle in ((ContinuousGenerator(c.lm.snapshot()),OracleContinuous(c.lm.snapshot())),(ResetGenerator(snap,rho,targets),OracleReset(snap,rho,targets))):
            a=random.Random(1126);b=random.Random(1126)
            for _ in range(100):self.assertEqual(producer.attempt(a),oracle.attempt(b))
            a=random.Random(61);b=random.Random(61);rejects=0
            for _ in range(50):
                x=accepted(producer,a);y=accepted_oracle(oracle,b);self.assertEqual(x,y);self.assertGreaterEqual(x[-1].count(' '),2)
                self.assertTrue(all(s.count(' ')<2 for s in x[:-1]));rejects+=len(x)-1
            self.assertGreater(rejects,0)
    def test_continuous_joint_prefix_probability_is_original(self):
        m=continuous();g=ContinuousGenerator(m.lm.snapshot());rng=random.Random(32)
        for _ in range(20):
            line=g.attempt(rng);p=g.law.first[line[0]];context=(START,line[0])
            for u in (*line[1:],EOS):p*=g.law.row(context)[u];context=(context[-1],u)
            self.assertAlmostEqual(math.log(float(p)),m.log_probability(tuple(line)),11)
    def test_censor_retains_prefix_next_event_and_rejected_attempts(self):
        class Zero:
            def randrange(self,*args):return 0
        for producer,oracle in ((ContinuousGenerator(continuous().lm.snapshot()),OracleContinuous(continuous().lm.snapshot())),(ResetGenerator(*fixture()[:3]),OracleReset(*fixture()[:3]))):
            with self.assertRaises(LineCensor) as a:accepted(producer,Zero(),cap=2)
            with self.assertRaises(OracleLineCensor) as b:accepted_oracle(oracle,Zero(),cap=2)
            self.assertEqual(a.exception.record(),b.exception.record());self.assertEqual(len(a.exception.prefix),2);self.assertIsNotNone(a.exception.next_event)
        class Short:
            def attempt(self,rng,cap):return 'a'
        with self.assertRaises(LineCensor) as e:accepted(Short(),None,attempt_cap=2)
        self.assertEqual(e.exception.rejected,['a','a']);self.assertEqual(e.exception.stage,'rejection_budget')
    def test_no_target_arguments_and_physical_fold_isolation(self):
        self.assertEqual(list(inspect.signature(ContinuousGenerator.attempt).parameters),['self','rng','cap']);self.assertEqual(list(inspect.signature(ResetGenerator.attempt).parameters),['self','rng','cap'])
        rows=[dict(source_index=i,fold=i%5,group=str(i)) for i in range(10)];fit,target=partition(rows,2);self.assertEqual([r['source_index'] for r in target],[2,7]);self.assertFalse({r['group'] for r in fit}&{r['group'] for r in target})
    def test_exact_collision_pairs_exhaustive_and_missing_single_line(self):
        options=('a a b','b a b','a b a','b b b')
        for lines in itertools.product(options,repeat=3):
            s=statistics(lines);equal=0;pairs=0
            for i in range(3):
                for j in range(i):
                    for a in lines[i].split():
                        for b in lines[j].split():pairs+=1;equal+=a==b
            self.assertEqual((s['equal_pairs'],s['all_pairs']),(equal,pairs));self.assertEqual(s,independent_statistics(lines))
        data=dict(a=['a a b'],b=['a b a','a b b']);self.assertEqual(cohort(data),independent_cohort(data));self.assertEqual(cohort(data)['single_line_groups'],1);self.assertIsNone(cohort(data)['groups'][0]['C'])
        with self.assertRaises(ValueError):statistics(['a  b'])
    def test_envelopes_fixed_practical_flags_and_all_cohorts(self):
        def c(v):return dict(C=v,mean_words=3.,mean_glyphs=5.,R=.2)
        reps=[c(.01+i*.000001) for i in range(39)]
        for actual,flag in ((.02,'UNDER'),(.001,'OVER'),(.0105,'NOT_FLAGGED_BY_THIS_CHECK')):
            a=comparison(c(actual),reps);self.assertEqual(a,independent_comparison(c(actual),reps));self.assertEqual(a['flag'],flag)
            expected='SAME_DIRECTION_MISMATCH_'+flag if flag in ('UNDER','OVER') else 'NO_SAME_DIRECTION_MISMATCH';self.assertEqual(both_views([a,a]),expected)
        with self.assertRaises(ValueError):comparison(c(.01),reps[:-1])
if __name__=='__main__':unittest.main()
