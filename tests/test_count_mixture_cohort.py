import unittest,math,copy,tempfile
from pathlib import Path
from fractions import Fraction as F
from src.statistics import count_mixture_cohort as p
from tools import E1161_oracle as a
from tools.E1161_io import guarded,marker,bounded
from src.statistics.count_cohort_authority import require_application,PROJECTION
from tools.E1151_io import R,load

class CountMixtureTests(unittest.TestCase):
    def fixture(self):
        grant=load('data/metadata/standing_reused_EVA_VAL_authority_20261031.json');prep={k:copy.deepcopy(grant[k]) for k in ('sources','groups','pages')};prep.update(protocol_sha256='p',projection=PROJECTION,producer_passes_per_file=1,auditor_passes_per_file=1);app=dict(status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',standing_grant_sha256='g',protocol_sha256='p',code_freeze_sha256='c',model_freeze_sha256='m',projection=PROJECTION,producer_passes_per_file=1,auditor_passes_per_file=1,**{k:copy.deepcopy(prep[k]) for k in ('sources','groups','pages')});return prep,grant,app
    def raw(self,n,s,mu):
        b=2/F(mu);return F(math.factorial(s+1))*b*b/(b+n)**(s+2)
    def test_exact_mixture_density_and_original_shared_leaf(self):
        from tools.E1135_oracle import exact_logs
        mus=['1/2','1','3','8','20'];rows=[dict(word_count=k) for k in (3,5,4)];g=dict(group='g',**p.leaf(rows));point=p.score([g],mus);old=exact_logs([3,5,4],mus)['shared'];self.assertAlmostEqual(point['GROUP_log_probability'],old,places=12);self.assertEqual(point['gain_bits'],0)
        other=dict(group='h',**p.leaf([dict(word_count=8)]));gp=math.prod(sum(self.raw(z['n'],z['S'],mu) for mu in mus)/5 for z in (g,other));cp=sum(self.raw(4,8,mu) for mu in mus)/5;expected=(math.log(gp.numerator)-math.log(gp.denominator)-math.log(cp.numerator)+math.log(cp.denominator))/math.log(2);self.assertAlmostEqual(p.score([g,other],mus)['gain_bits'],expected,places=12)
    def test_mixture_entire_leaf_marginal_and_normalization(self):
        betas=[F(1),F(2),F(3),F(4),F(5)]
        for xs in ((0,0),(0,2),(1,3)):
            s=sum(xs);fact=math.prod(math.factorial(x) for x in xs);marg=sum(b*b*math.factorial(s+1)/(fact*(b+5)**(s+2))*(1-F(3)/(b+5))**(-s-2) for b in betas)/5;leaf=sum(b*b*math.factorial(s+1)/(fact*(b+2)**(s+2)) for b in betas)/5;self.assertEqual(marg,leaf)
        self.assertEqual(sum(b*b/(b+1)**2*(1-1/(b+1))**-2 for b in betas)/5,1)
    def test_group_J_inside_leaf_not_global(self):
        mus=['1/2','1','3','8','20'];gs=[dict(group='a',n=1,S=0,factorial_log_probability=0),dict(group='b',n=1,S=10,factorial_log_probability=math.lgamma(11))];right=math.prod(sum(self.raw(g['n'],g['S'],mu) for mu in mus)/5 for g in gs);wrong=sum(math.prod(self.raw(g['n'],g['S'],mu) for g in gs) for mu in mus)/5;self.assertNotEqual(right,wrong);self.assertGreater(abs(math.log(float(right/wrong))),.01)
    def test_homogeneous_heterogeneous_and_oracle(self):
        mus=['2']*5
        for S,positive in ((20,False),(0,True)):
            gs=[dict(group='a',n=20,S=S,factorial_log_probability=0),dict(group='b',n=20,S=40-S,factorial_log_probability=0)];x=p.score(gs,mus);y=a.score(gs,mus);self.assertEqual(x['gain_bits']>0,positive);self.assertAlmostEqual(x['gain_bits'],y['gain_bits'],places=11)
    def test_prefix_counts_without_body_decoding(self):
        from src.statistics.shared_count_transport import project
        from tools.E1135_oracle import project_independent
        lines=[b'{"source_index":7,"locus":"f13r.1","index":'+str(i).encode()+b',"page":"f13r","group":"f13","base":\xffINVALID_BODY\n' for i in (1,2)];scope=dict(groups=['f13'],pages=['f13r']);split={'f13':dict(split='validation',pages=['f13r'])};x=project(lines,scope,split);self.assertEqual(x,project_independent(lines,scope,split));self.assertEqual(x[0]['word_count'],3)
        with self.assertRaises(ValueError):list(bounded(lines,cap=5))
    def test_standing_missing_app_before_checks(self):
        prep,grant,app=self.fixture();calls=[]
        for bad in (None,dict(app,status='APPROVED_BY_HUMAN'),dict(app,code_freeze_sha256='bad')):
            with self.assertRaises(PermissionError):guarded(prep,grant,'g','c','m',bad,lambda:calls.append('SOURCE'))
        self.assertEqual(calls,[]);self.assertTrue(require_application(prep,grant,'g','c','m',app))
    def test_no_source_page_role_or_pass_expansion(self):
        prep,grant,app=self.fixture()
        for k,v in [('groups',prep['groups']+['f57']),('sources',{}),('projection','spelling'),('producer_passes_per_file',2)]:
            bad=dict(prep);bad[k]=v
            with self.assertRaises(PermissionError):require_application(bad,grant,'g','c','m',app)
    def test_exclusive_marker_and_joint_bootstrap(self):
        prep,_,_=self.fixture()
        with tempfile.TemporaryDirectory(dir=R/'tmp') as folder:
            self.assertTrue(Path(folder).resolve().is_relative_to((R/'tmp').resolve()))
            folder=Path(folder).relative_to(R).as_posix();marker(folder,'producer','ZL_EVA',prep)
            with self.assertRaises(FileExistsError):marker(folder,'producer','ZL_EVA',prep)
        gs=[dict(group='a',n=2,S=2,factorial_log_probability=0),dict(group='b',n=3,S=7,factorial_log_probability=0)];mus=['1','2','3','4','5'];x=p.bootstrap(gs,mus,1161999);y=a.bootstrap(gs,mus,1161999);self.assertEqual(x['indices'],y['indices']);self.assertLess(max(abs(u-v) for u,v in zip(x['draws'],y['draws'])),1e-11)
