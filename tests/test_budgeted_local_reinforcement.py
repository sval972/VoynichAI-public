import unittest,math,itertools,copy,tempfile
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import patch
import numpy as np
from src.statistics import budgeted_local_reinforcement as p
from src.statistics import reinforcement_evaluation as ev
from tools import budgeted_reinforcement_oracle as o
from src.statistics.word_budget_sampling import fixture_arrays,BudgetCensor
from tools.E1131_sampling_oracle import SamplingOracle
from tools import E1169_io as io

def engines():
    a=fixture_arrays(2);b=SamplingOracle.__new__(SamplingOracle)
    b.rows=SimpleNamespace(n=a.g,gs=a.gs,first=a.first.copy(),glyph=a.glyph.copy(),space=a.space.copy(),end=a.end.copy(),post=a.jump.copy())
    b.g=a.g;b.gs=a.gs;b.hs=[None];b.scales=[None];b.cache={};b.deadline=None;b.max_tail=0.;b.max_iterations=0
    return a,b

class TestWriter(unittest.TestCase):
    def test_block_mass_zero_identity_word_reset_and_causality(self):
        base=np.array([.2,.3,.1,.4]);line=p.Memory(2,'LINE');word=p.Memory(2,'WORD')
        self.assertTrue(np.array_equal(line.probabilities(base,2,2,0),base))
        for m in (line,word):m.observe(2,2,2,0)
        after=line.probabilities(base,2,2,0);self.assertAlmostEqual(after[2],(20*.1+.5)/21);self.assertAlmostEqual(after[2:].sum(),.5)
        self.assertTrue(np.array_equal(word.probabilities(base,2,2,0),base));self.assertTrue(np.array_equal(base,np.array([.2,.3,.1,.4])))
        a,b=engines();r=p.Writer(a,'LINE').score('a a a',3);s=p.Writer(a,'WORD').score('a a a',3)
        self.assertAlmostEqual(math.exp(r['conditional_log_probability']-s['conditional_log_probability']),22/21,places=11)
        self.assertAlmostEqual(r['conditional_log_probability'],o.Writer(b,'LINE').score('a a a',3)['conditional_log_probability'],places=11)
        self.assertEqual(r,p.Writer(a,'LINE').score('a a a',3))

    def test_exhaustive_stopped_strings_have_exact_length_mass(self):
        a,b=engines();writers=[p.Writer(a,m) for m in p.MODES]+[o.Writer(b,m) for m in p.MODES]
        # Constant .6internal/.4wordexit fixture: all normalized glyph urns share length law.
        for N in range(2,7):
            totals=[[] for _ in writers]
            for letters in itertools.product('ab',repeat=N):
                s=''.join(letters)
                for cut in range(1,N):
                    line=s[:cut]+' '+s[cut:]
                    for j,w in enumerate(writers):totals[j].append(math.exp(w.score(line,2)['conditional_log_probability']))
            expected=(N-1)*.4**2*.6**(N-2)
            for values in totals:self.assertAlmostEqual(math.fsum(values),expected,places=11)

    def test_static_identity_and_base_arrays_never_mutated(self):
        a,b=engines();arrays=[getattr(a,k).copy() for k in ('first','glyph','space','end','jump')];line='ab ba ab';base=a.log_probability(line,3)
        for mode in p.MODES:
            self.assertAlmostEqual(p.Writer(a,mode).score(line,3)['conditional_log_probability'],base,places=11)
            p.Writer(a,mode).score('aaaa aaaa aaaa',3)
        self.assertEqual(base,a.log_probability(line,3))
        for key,old in zip(('first','glyph','space','end','jump'),arrays):self.assertTrue(np.array_equal(getattr(a,key),old))

    def test_independent_sample_score_rng_rare_events_and_censor(self):
        a,b=engines()
        for mode in p.MODES:
            left=p.Writer(a,mode);right=o.Writer(b,mode);ra=np.random.Generator(np.random.PCG64(26));rb=np.random.Generator(np.random.PCG64(26))
            for _ in range(60):
                x=left.sample(ra,4);y=right.sample(rb,4);self.assertEqual(x['line'],y['line']);self.assertEqual(x['events'],y['events'])
                self.assertAlmostEqual(x['conditional_log_probability'],right.score(x['line'],4)['conditional_log_probability'],places=9)
                self.assertAlmostEqual(x['conditional_log_probability'],left.score(x['line'],4)['conditional_log_probability'],places=11)
                self.assertEqual(ra.bit_generator.state,rb.bit_generator.state)
            for writer in (left,right):
                with self.assertRaises(BudgetCensor):writer.sample(np.random.default_rng(2),3,cap=1)
                with self.assertRaises(TypeError):writer.sample(np.random.default_rng(2),3,prefix='a ')
        with self.assertRaises(ValueError):p.Writer(a,'PREFIX')
        with self.assertRaises(ValueError):p.Writer(a,'LINE').score('a  a a',3)

    def test_complete_CDB_and_conjunction_without_control_rescue(self):
        groups={'g0':['ay qk az','ay qn bz'],'g1':['az qk ay']};a=ev.stats(groups);b=ev.stats(groups,True);ev.near(a,b)
        self.assertEqual(a['B']['cells'],[3,1,0,2]);self.assertAlmostEqual(a['B']['B'],1-1/4)
        with self.assertRaises(ev.BoundarySupport):ev.stats({'g':['aa bb cc','aa bb cc']})
        generation={mode:{f:dict(flag='NOT_FLAGGED_BY_THIS_CHECK') for f in ('C','D','B')} for mode in ev.MODELS}
        prediction={key:dict(mean=.02,low=.001) for key in ev.CONTRASTS}
        configs=[dict(configuration=v,prediction=copy.deepcopy(prediction),generation=copy.deepcopy(generation)) for v in ('ZL_EVA','IT_EVA')]
        self.assertEqual(ev.decision(configs),'BUDGETED_LOCAL_REINFORCEMENT_JOINT_CRITERION_MET');configs[0]['generation']['LINE']['D']['flag']='UNDER'
        self.assertEqual(ev.decision(configs),'LOCAL_REINFORCEMENT_JOINT_CRITERION_NOT_MET');configs[0]['generation']['LINE']['D']['flag']='NOT_FLAGGED_BY_THIS_CHECK';configs[1]['prediction']['LINE_over_WORD']['mean']=.005
        self.assertEqual(ev.decision(configs),'LOCAL_REINFORCEMENT_JOINT_CRITERION_NOT_MET')

    def test_bootstrap_independent_and_source_guards(self):
        gs=[dict(group=f'g{i}',glyphs=100,gains_bits={k:i-1.2 for k in ev.CONTRASTS}) for i in range(5)];ev.near(ev.bootstrap(gs,2),ev.bootstrap(gs,2,True))
        reg=dict(sources=io.SOURCES)
        with tempfile.TemporaryDirectory(dir=io.R/'tmp') as d:
            rel=Path(d).relative_to(io.R).as_posix();io.write(f'{rel}/producer_ZL_EVA_source_started.json',{})
            with patch.object(Path,'read_bytes',side_effect=AssertionError('No original source I/O')):
                with self.assertRaises(FileExistsError):io.source(rel,'producer','ZL_EVA',reg)
                with self.assertRaises(PermissionError):io.source(rel,'producer','STA',reg)

    def test_training_fit_barrier_and_generation_template_contract(self):
        from tools.E1169_work import common_draws
        rows=[];split={};fits={'ZL_EVA':{str(f):[] for f in range(5)}}
        for i in range(682):
            g=f'g{i%43}';split[g]=dict(split='train',pages=[g+'r']);rows.append(dict(source_index=i,locus=f'{g}r.{i}',page=g+'r',group=g,fold=(i%43)%5,line='ay qk az',K=3,glyphs=6))
        self.assertEqual(len(ev.frame(rows,split,fits,'ZL_EVA')),682)
        split['g0']['split']='validation'
        with self.assertRaises(AssertionError):ev.frame(rows,split,fits,'ZL_EVA')
        split['g0']['split']='train';fits['ZL_EVA']['0']=['g0']
        with self.assertRaises(AssertionError):ev.frame(rows,split,fits,'ZL_EVA')
        template={k:rows[0][k] for k in ('source_index','locus','page','group','fold')};common=common_draws(np.random.default_rng(3),{'g0':[template]*3},'5','1/2',{})
        self.assertEqual(len(common['g0']['K']),3);self.assertTrue(all(k>=3 for k in common['g0']['K']))
        with self.assertRaises(AssertionError):common_draws(np.random.default_rng(3),{'g0':[dict(template,K=rows[0]['K'])]},'5','1/2',{})
