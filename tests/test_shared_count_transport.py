import unittest,json,copy,math
from fractions import Fraction as F
from src.statistics.shared_count_transport import metadata_prefix,project,require_scope,evaluate,readiness,summarize
from tools.E1135_oracle import project_independent,exact_logs
def line(index=1,locus='f13r.1',source=1,body=b'\xffNOT_UTF8_NOT_PARSED'):
    return ('{"source_index":'+str(source)+',"locus":"'+locus+'","index":'+str(index)+',"page":"f13r","group":"f13","base":').encode()+body+b'\n'
class SharedCountTransportTests(unittest.TestCase):
    def test_scope_refusal_precedes_any_source_checker(self):
        from tools.E1135_io import guarded_check
        called=[]
        with self.assertRaises(PermissionError):guarded_check(dict(protocol_sha256='p',groups=[],pages=[],sources={}), 'c','t',None,lambda:called.append('sourcehash'))
        self.assertEqual(called,[])
    def test_exact_pass_marker_cannot_be_reused(self):
        import tempfile
        from pathlib import Path
        from tools.E1135_io import begin_pass,R
        (R/'tmp').mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=R/'tmp') as name:
            folder=Path(name);self.assertTrue(folder.resolve().is_relative_to((R/'tmp').resolve()))
            with self.assertRaises(PermissionError):begin_pass(folder,'producer','ZL_EVA',False,'fixture','h')
            self.assertEqual(list(folder.iterdir()),[]);begin_pass(folder,'producer','ZL_EVA',True,'fixture','h')
            with self.assertRaises(FileExistsError):begin_pass(folder,'producer','ZL_EVA',True,'fixture','h')
    def test_one_line_ensemble_finite_mass_known_nb2_tail(self):
        mus=['1','2','3','4','5'];mass=sum(math.exp(evaluate([k],mus)['shared_log_probability']) for k in range(3,64));m=60
        expected=sum(1-(1-F(2,1)/(2+F(mu)))**(m+1)*(1+(m+1)*F(2,1)/(2+F(mu))) for mu in mus)/5
        self.assertAlmostEqual(mass,float(expected),places=13)
    def scope(self):return dict(groups=['f13'],pages=['f13r'])
    def split(self):return {'f13':dict(split='validation',pages=['f13r'])}
    def test_binary_prefix_body_never_decoded_and_complete_count(self):
        raw=[line(1),line(2),line(3)];p=project(raw,self.scope(),self.split());self.assertEqual(p[0]['word_count'],4);self.assertEqual(p,project_independent(raw,self.scope(),self.split()));self.assertNotIn('base',p[0])
    def test_gaps_duplicates_wrongprefix_scope_and_identity_refused(self):
        for raw in ([line(1),line(3)],[line(1),line(1)],[line(0),line(1)],[line(1)], [b'{"page":"f13r","source_index":1}']):
            with self.assertRaises((ValueError,KeyError)):project(raw,self.scope(),self.split())
        with self.assertRaises(ValueError):project([line(1),line(2)],dict(groups=['f17'],pages=['f17r']),self.split())
        for b in (line().replace(b'"index":1',b'"index":true'),line().replace(b'"locus":"f13r.1"',b'"locus":{"x":"f13r.1"}'),line().replace(b'"page":"f13r"',b'"page":"f57r"')):
            with self.assertRaises(ValueError):project([b,line(2)],self.scope(),self.split())
    def test_missing_or_old_approval_does_not_authorize(self):
        p=dict(protocol_sha256='p',groups=['f13'],pages=['f13r'],sources={'a':'h'})
        for a in (None,{},dict(status='APPROVED_BY_HUMAN',human_instruction='old unrelated scope')):
            with self.assertRaises(PermissionError):require_scope(p,'c','t',a)
        a=dict(status='APPROVED_BY_HUMAN',human_instruction='Authorize this exact count scope',protocol_sha256='p',code_freeze_sha256='c',train_freeze_sha256='t',groups=['f13'],pages=['f13r'],sources={'a':'h'},projection='five-metadata-fields-counts-only',producer_passes_per_file=1,auditor_passes_per_file=1);self.assertTrue(require_scope(p,'c','t',a));a['sources']={'b':'h'}
        with self.assertRaises(PermissionError):require_scope(p,'c','t',a)
    def test_exact_fivefold_mixtures_and_singleton_marginals(self):
        mus=['4','5/2','3','7','11/3']
        for counts in ([3],[7],[3,3],[3,7,4],[10,3,8,5]):
            p=evaluate(list(counts),mus);q=exact_logs(counts,mus);self.assertAlmostEqual(p['independent_log_probability'],q['independent'],places=11);self.assertAlmostEqual(p['shared_log_probability'],q['shared'],places=11)
            if len(counts)==1:self.assertEqual(p['gain_bits'],0)
        for counts in ([],[2],[True]):
            with self.assertRaises(ValueError):evaluate(counts,mus)
    def test_readiness_and_bootstrap_not_emptygroup_zero(self):
        scope=[f'f{i}' for i in range(11)];rows=[dict(group=g) for g in scope[:10] for _ in range(10)];self.assertTrue(readiness(rows,scope)['ready']);self.assertEqual(readiness(rows,scope)['group_lines'][scope[-1]],0)
        gs=[dict(group=g,score=dict(gain_bits_per_line=.2,gain_bits=2,n=10)) for g in scope[:10]];s=summarize(gs,1135);self.assertTrue(s['passed']);self.assertEqual(len(s['indices']),2000)
if __name__=='__main__':unittest.main()
