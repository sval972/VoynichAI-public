import unittest,itertools,math
from fractions import Fraction as F
from src.statistics.causal_onset import OnsetRows,OnsetHarmonics,raw_score,bootstrap,decision
from src.statistics.productive_q_words import StoppedUnits,START,EOS
from src.statistics.word_budget_sampling import ConditionalWordSampler
from tools.E1140_onset_oracle import OnsetOracle,OnsetNeumann
import numpy as np

class TinyRole:
    glyphs=('a','b');first={'a':F(1,2),'b':F(1,2)}
    def row(self,role,h):
        if h[-1]==' ':return {'a':F(1,4),'b':F(3,4)} if role=='BODY' else {'a':F(3,4),'b':F(1,4)}
        c,s,e=(F(1,2),F(3,8),F(1,8)) if role=='FIRST' else (F(2,5),F(3,10),F(3,10));return {'a':c/2,'b':c/2,' ':s,EOS:e}
    def global_row(self,h):return {'a':F(1,4),'b':F(3,4)} if h[-1]==' ' else {'a':F(1,4),'b':F(1,4),' ':F(1,4),EOS:F(1,4)}

def probability(law,line):
    h=(START,line[0]);p=law.first[line[0]];role='FIRST'
    for u in [*line[1:],EOS]:
        p*=law.row(role,h)[u];h=(h[-1],u)
        if u==' ':role='BODY'
    return p

class OnsetTests(unittest.TestCase):
    def fit(self):
        lines=['aa ab ba','aba b aa','b aa ab'];s=StoppedUnits([(tuple(l),'LINE') for l in lines],('a','b',' '),forbidden_first=' ').snapshot();return lines,s,OnsetRows(s,lines),OnsetOracle(s,lines)
    def test_original_counts_split_initial_and_causal_space_handoff(self):
        lines,s,p,o=self.fit();self.assertEqual(p.snapshot(),o.snapshot());self.assertEqual(p.first,o.first);row=p.row('FIRST',(START,START));total=sum(row[u] for u in p.glyphs);self.assertEqual({u:row[u]/total for u in p.glyphs},p.first)
        x=raw_score(p,'aa ab ba');firstspace=next(i for i,e in enumerate(x['events']) if e['unit']==' ');self.assertTrue(all(e['role']=='FIRST' for e in x['events'][:firstspace+1]));self.assertTrue(all(e['role']=='BODY' for e in x['events'][firstspace+1:]));self.assertEqual(x['events'][firstspace+1]['context'][-1],' ')
        with self.assertRaises(AssertionError):OnsetRows(s,lines[:-1])

    def test_exact_role_backoff_valid_space_and_independent_rows(self):
        lines,s,p,o=self.fit()
        for role in ('FIRST','BODY'):
            for a,b in itertools.product((START,' ','a','b'),('a','b',' ')):
                q=p.row(role,(a,b));self.assertEqual(q,o.row(role,(a,b)));self.assertEqual(sum(q.values()),1);self.assertGreater(min(q.values()),0)
                if b==' ':self.assertEqual(set(q),{'a','b'})

    def test_word_mass_analytic_teacher_and_independent_neumann(self):
        law=TinyRole();p=OnsetHarmonics(law);o=OnsetNeumann(law)
        for k in range(1,12):
            expected=F(1,4) if k==1 else F(3,4)*F(1,2)**(k-1);self.assertAlmostEqual(p.word_log(k),math.log(float(expected)),places=12);self.assertAlmostEqual(p.word_log(k),o.word_log(k),places=12)
        # Finite strings plus a known total-glyph tail bound qualify conditional mass.
        for k in (1,2,3):
            mass=F(0)
            for N in range(k,8):
                for us in itertools.product('ab',repeat=N):
                    for cuts in itertools.combinations(range(1,N),k-1):mass+=probability(law,''.join((' ' if i in cuts else '')+u for i,u in enumerate(us)))
            z=F(1,4) if k==1 else F(3,4)*F(1,2)**(k-1);self.assertLessEqual(mass,z);self.assertLessEqual(z-mass,F(7,8)**7)

    def test_equal_role_collapse_to_original_global_conditional_law(self):
        class Equal(TinyRole):
            def row(self,role,h):return self.global_row(h)
        law=Equal();p=OnsetHarmonics(law);g=2;glyph=np.full((4,2,2),.25);space=np.full((4,2),.25);end=np.full((4,2),.25);post=np.tile([.25,.75],(2,1));old=ConditionalWordSampler.__new__(ConditionalWordSampler);old.setup(law.glyphs,np.array([.5,.5]),glyph,space,end,post)
        for k in range(1,9):self.assertAlmostEqual(p.word_log(k),old.word_log(k),places=12)
        for line in ('a','a b','ab a bb'):
            x=raw_score(law,line);self.assertEqual(x['FIRST_raw_gain_nats'],0);self.assertEqual(x['BODY_raw_gain_nats'],0);self.assertAlmostEqual(x['ONSET_raw_log_probability']-p.word_log(len(line.split(' '))),old.log_probability(line,len(line.split(' '))),places=12)

    def test_full_group_count_cancellation_and_components(self):
        law=TinyRole();h=OnsetHarmonics(law);line='aa ab ba';x=raw_score(law,line);self.assertAlmostEqual(x['FIRST_raw_gain_nats']+x['BODY_raw_gain_nats'],x['ONSET_raw_log_probability']-x['GLOBAL_raw_log_probability'],places=12)
        oldspell=-10.;newspell=x['ONSET_raw_log_probability']-h.word_log(3)
        for common in (F(1,10),F(9,10)):
            base=math.log(float(common))+oldspell;new=math.log(float(common))+newspell;self.assertAlmostEqual(new-base,newspell-oldspell,places=12)
        for bad in ('',' a b','a  b','a b '):
            with self.assertRaises(ValueError):raw_score(law,bad)
        with self.assertRaises(ValueError):h.word_log(65)

    def test_paired_weighting_opposed_teachers_and_strict_margin(self):
        gs=[dict(group=str(i),glyphs=100,gain_bits=2) for i in range(4)];b=bootstrap(gs,1140);self.assertAlmostEqual(b['summary']['mean'],.02);self.assertEqual(decision([b['summary']]*2),'CAUSAL_ONSET_PREDICTIVE_ADVANTAGE');self.assertEqual(decision([dict(mean=.01,low=.01)]*2),'ONSET_CRITERION_NOT_MET');gs[-1]['gain_bits']=-20;self.assertLess(bootstrap(gs,1140)['summary']['mean'],0)

if __name__=='__main__':unittest.main()
