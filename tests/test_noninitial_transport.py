import unittest,json,copy,math
from fractions import Fraction as F
from src.statistics.noninitial_transport import project,evaluate,require_scope,PROJECTION,MODELS
from tools.E1151_oracle import project as other_project,evaluate as other_evaluate
from tools.E1151_io import guarded

class TransportTests(unittest.TestCase):
    def fixture(self):
        scope=dict(groups=['f13'],pages=['f13r']);split={'f13':dict(split='validation',pages=['f13r'])}
        rows=[dict(source_index=7,locus='f13r.1',index=i,page='f13r',group='f13',base=b,role='UNUSED',q=q,y=y,excluded=not b,analysis_role='validation') for i,b,q,y in [(1,[],True,True),(2,['a'],False,False)]]
        return scope,split,rows
    def raw(self,rows):return [(json.dumps(r,separators=(',',':'))+'\n').encode() for r in rows]
    def test_original_collector_firstword_absence_and_q_only(self):
        from src.statistics.q_prefix_validation import collect_validation
        source=dict(split='validation',tokens=['b','q','a'],locus_id='f13r.1',page='f13r',folio_group='f13');_,ledger=collect_validation([(7,source)],'EVA');scope,split,_=self.fixture();x=project(self.raw(ledger),scope,split,'abq');y=other_project(self.raw(ledger),scope,split,'abq');self.assertEqual(x,y);self.assertEqual(x[0]['tail'],'q a');self.assertEqual(x[0]['K'],3);self.assertEqual(x[0]['observed_glyphs'],2)
        source['tokens'][0]='aaay';_,new=collect_validation([(7,source)],'EVA');self.assertEqual(x,project(self.raw(new),scope,split,'abq'))
    def test_unadmitted_body_never_decoded(self):
        s,sp,rows=self.fixture();raw=self.raw(rows);raw[0]=raw[0].replace(b'"group":"f13"',b'"group":"f57"').split(b'"base":')[0]+b'"base":INVALID';
        with self.assertRaises(ValueError):project(raw,s,sp,'abq')
        with self.assertRaises(AssertionError):other_project(raw,s,sp,'abq')
    def test_duplicate_missing_noncontiguous_unknown_and_overcap_refused(self):
        s,sp,rows=self.fixture()
        variants=[]
        x=copy.deepcopy(rows);x[1]['index']=1;variants.append(x)
        x=copy.deepcopy(rows);x[1]['base']=['z'];variants.append(x)
        x=copy.deepcopy(rows);x[0]['q']=False;variants.append(x)
        x=copy.deepcopy(rows);x[0]['analysis_role']='train';variants.append(x)
        variants.append(rows[:1]);variants.append(rows+[dict(rows[1],index=i) for i in range(3,65)])
        for x in variants:
            with self.assertRaises((ValueError,AssertionError)):project(self.raw(x),s,sp,'abq')
            with self.assertRaises((ValueError,AssertionError)):other_project(self.raw(x),s,sp,'abq')
        raw=self.raw(rows);raw[0]=raw[0].replace(b'"q":true',b'"q":true,"q":false')
        with self.assertRaises(ValueError):project(raw,s,sp,'abq')
    def test_y_role_ignored_and_index_identity_preserved(self):
        s,sp,x=self.fixture();a=project(self.raw(x),s,sp,'abq');x[0]['y']='THIS IS NOT A FEATURE';x[0]['role']=None;self.assertEqual(a,project(self.raw(x),s,sp,'abq'));self.assertEqual(a,other_project(self.raw(x),s,sp,'abq'))
    def ensemble(self):
        fs=[dict(fold=j,mu=str(F(j+1,2)),prior_A='2/5') for j in range(5)];rs=[]
        for k in (3,7):
            lp={str(j):{m:{'A':-float(2+j if m==MODELS[0] else 8-j),'B':-float(4+j if m==MODELS[0] else 9-j)} for m in MODELS} for j in range(5)};rs.append(dict(K=k,component_log_probabilities=lp))
        return fs,rs
    def test_count_inside_fold_mixture_and_independent_replay(self):
        from src.statistics.shared_count_transport import logmean
        fs,rs=self.ensemble();a=evaluate(rs,fs);b=other_evaluate(rs,fs);self.assertAlmostEqual(a['gain_bits'],b['gain_bits'],places=11)
        wrong=(logmean([f['conditional_style_log_probabilities'][MODELS[0]] for f in a['folds']])-logmean([f['conditional_style_log_probabilities'][MODELS[1]] for f in a['folds']]))/math.log(2);self.assertGreater(abs(wrong-a['gain_bits']),.01)
    def test_uniform_group_fold_and_class_mixture_normalized(self):
        # Finite binary observation fixture, common count outcome, shared J/class.
        from itertools import product
        total=0.
        for xs in product((0,1),repeat=2):
            for count_event in (0,1):
                joint=0.
                for j in range(5):
                    pk=(j+1)/7 if count_event else 1-(j+1)/7
                    for c,pc in [(0,.4),(1,.6)]:
                        prob=(j+c+1)/8;joint+=pk*pc*math.prod(prob if x else 1-prob for x in xs)/5
                total+=joint
        self.assertAlmostEqual(total,1.,places=12)
    def test_scope_guard_before_checker_and_exact_binding(self):
        p=dict(protocol_sha256='p',groups=['f13'],pages=['f13r'],sources={'file':'sha'});a=dict(status='APPROVED_BY_HUMAN',human_instruction='fixture only',protocol_sha256='p',code_freeze_sha256='c',model_freeze_sha256='m',groups=p['groups'],pages=p['pages'],sources=p['sources'],projection=PROJECTION,producer_passes_per_file=1,auditor_passes_per_file=1);seen=[]
        for bad in (None,dict(a,projection='counts-only'),dict(a,groups=['f57']),dict(a,auditor_passes_per_file=2)):
            with self.assertRaises(PermissionError):guarded(p,'c','m',bad,lambda:seen.append('OPEN'))
        self.assertEqual(seen,[]);self.assertTrue(require_scope(p,'c','m',a));guarded(p,'c','m',a,lambda:seen.append('CHECK'));self.assertEqual(seen,['CHECK'])
    def test_pass_marker_exclusive_before_source_read(self):
        import tempfile
        from pathlib import Path
        from tools.E1151_io import write,R
        with tempfile.TemporaryDirectory(dir=R/'tmp') as d:
            p=(Path(d)/'producer_ZL_EVA_started.json').relative_to(R).as_posix();write(p,dict(one_pass_only=True))
            with self.assertRaises(FileExistsError):write(p,dict(one_pass_only=True))
