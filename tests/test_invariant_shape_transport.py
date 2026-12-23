import unittest,copy,math,tempfile,json
from pathlib import Path
from src.statistics.invariant_shape_transport import project,evaluate,require_application,PROJECTION
from tools.E1156_oracle import evaluate as other_evaluate
from tools.E1156_io import guarded,marker
from tools.E1151_io import load,R

class ShapeTransportTests(unittest.TestCase):
    def fixture(self):
        g=load('data/metadata/standing_reused_EVA_VAL_authority_20261031.json');p={k:copy.deepcopy(g[k]) for k in ('sources','groups','pages')};p.update(protocol_sha256='p',projection=PROJECTION,producer_passes_per_file=1,auditor_passes_per_file=1);a=dict(status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',standing_grant_sha256='g',protocol_sha256='p',code_freeze_sha256='c',model_freeze_sha256='m',projection=PROJECTION,producer_passes_per_file=1,auditor_passes_per_file=1,**{k:copy.deepcopy(p[k]) for k in ('sources','groups','pages')});return p,g,a
    def test_standing_exact_boundary_and_missing_application_before_check(self):
        p,g,a=self.fixture();called=[]
        for bad in (None,dict(a,code_freeze_sha256='bad'),dict(a,status='APPROVED_BY_HUMAN'),dict(a,auditor_passes_per_file=2),dict(a,sources={})): 
            with self.assertRaises(PermissionError):guarded(p,g,'g','c','m',bad,lambda:called.append('SOURCE'))
        self.assertEqual(called,[]);self.assertTrue(require_application(p,g,'g','c','m',a));guarded(p,g,'g','c','m',a,lambda:called.append('REGULAR'));self.assertEqual(called,['REGULAR'])
    def test_no_grant_source_page_role_or_pass_expansion(self):
        p,g,a=self.fixture()
        for key,value in [('groups',p['groups']+['f57']),('pages',p['pages']+['f57r']),('sources',dict(p['sources'],extra='hash')),('producer_passes_per_file',2),('projection','glyphs')]:
            bad=dict(p);bad[key]=value
            with self.assertRaises(PermissionError):require_application(bad,g,'g','c','m',a)
    def test_q_only_length_no_spelling_or_y_feature(self):
        from src.statistics.q_prefix_validation import collect_validation
        source=dict(split='validation',tokens=['aaa','q','ab'],locus_id='f13r.1',page='f13r',folio_group='f13');_,ledger=collect_validation([(7,source)],'EVA');raw=lambda rows:[(json.dumps(r,separators=(',',':'))+'\n').encode() for r in rows];scope=dict(groups=['f13'],pages=['f13r']);split={'f13':dict(split='validation',pages=['f13r'])};a=project(raw(ledger),scope,split,'abq');b=project(raw(ledger),scope,split,'abq',True);self.assertEqual(a,b);self.assertEqual(a[0]['lengths'],[1,2]);self.assertNotIn('tail',a[0]);ledger[0]['y']=not ledger[0]['y'];ledger[0]['role']='unused';self.assertEqual(a,project(raw(ledger),scope,split,'abq'))
    def test_count_inside_J_and_independent_mixture(self):
        fs=[dict(fold=j,mu=str((j+1)/2),prior_A='2/5') for j in range(5)];rows=[]
        for K in (3,8):
            rows.append(dict(K=K,component_log_probabilities={str(j):dict(A=-float(2+j),B=-float(8-j)) for j in range(5)}))
        x=evaluate(rows,fs);y=other_evaluate(rows,fs);self.assertAlmostEqual(x['gain_bits'],y['gain_bits'],places=11)
        from src.statistics.shared_count_transport import logmean
        wrong=(logmean([p['style_log_probabilities']['GROUP_STYLE'] for p in x['folds']])-logmean([p['style_log_probabilities']['IID_STYLE'] for p in x['folds']]))/math.log(2);self.assertGreater(abs(wrong-x['gain_bits']),.001)
    def test_singleton_and_equal_profile_marginals(self):
        fs=[dict(fold=j,mu='2',prior_A='2/5') for j in range(5)];r=dict(K=3,component_log_probabilities={str(j):dict(A=-2.,B=-4.) for j in range(5)});self.assertEqual(evaluate([r],fs)['gain_bits'],0)
        r['component_log_probabilities']={str(j):dict(A=-2.,B=-2.) for j in range(5)};self.assertAlmostEqual(evaluate([r,r],fs)['gain_bits'],0.,places=12)
    def test_exclusive_new_source_marker(self):
        p,g,a=self.fixture()
        with tempfile.TemporaryDirectory(dir=R/'tmp') as d:
            folder=Path(d).relative_to(R).as_posix();marker(folder,'producer','ZL_EVA',p)
            with self.assertRaises(FileExistsError):marker(folder,'producer','ZL_EVA',p)
            with self.assertRaises(ValueError):marker(folder,'producer','ZL_STA',p)
