import unittest,math,json,copy,gzip,hashlib,tempfile,random
from pathlib import Path
from fractions import Fraction as F
from unittest.mock import patch
from src.statistics import tail_space_transport as p
from tools import E1179_oracle as o,E1179_io as io
from tools.E1179_work import main,evaluate
from tools.E1179_owned import models
from src.statistics.tail_hidden_spaces import Projector
from tools.E1178_oracle import Projector as AuditProjector
from src.statistics.eligible_line import FrozenRows
from src.statistics.emission_main_effect import TiltRows
from tools.E1124_line_oracle import LineOracle
from tools.E1149_oracle import TiltOracle
from src.statistics.productive_q_words import START,EOS

def scope_split():
    return dict(groups=io.GROUPS,pages=io.PAGES),{g:dict(split='validation',pages=[g+'r',g+'v']) for g in io.GROUPS}
def raw(words=('q','ab'),group='f107',missing=False):
    page=group+'r';rows=[]
    for i,w in enumerate(words,1):
        q=w[0]=='q';base=list(w[1:] if q else w);e=dict(source_index=0,locus=page+'.OWNED0',index=i+(1 if missing and i>1 else 0),page=page,group=group,base=base,role='SECOND' if i==1 else 'LAST',q=q,y=bool(i%2),excluded=not base,analysis_role='validation');rows.append(json.dumps(e,separators=(',',':')).encode()+b'\n')
    return rows

class TransportTests(unittest.TestCase):
    def test_projection_preserves_qonly_and_ignores_y_role_and_old_tail_cuts(self):
        scope,split=scope_split()
        for module in (p,o):
            r=module.project(raw(),scope,split,io.ALPHABET);self.assertEqual(r[0]['G_tail'],'qab');self.assertEqual(r[0]['K'],3)
            changed=[json.dumps({**json.loads(x),'y':False,'role':'IGNORED'},separators=(',',':')).encode()+b'\n' for x in raw()];self.assertEqual(r,module.project(changed,scope,split,io.ALPHABET))
            self.assertEqual(module.project(raw(('a','b','cd')),scope,split,io.ALPHABET),module.project(raw(('ab','c','d')),scope,split,io.ALPHABET))
        self.assertEqual(p.project(raw(),scope,split,io.ALPHABET),o.project(raw(),scope,split,io.ALPHABET))
    def test_ownership_precedes_body_and_no_schema_index_or_alphabet_repair(self):
        scope,split=scope_split();outside=b'{"source_index":0,"locus":"f57r.OWNED0","index":1,"page":"f57r","group":"f57","base":BROKEN}\n'
        for module in (p,o):
            with patch('json.loads',side_effect=RuntimeError('Body must remain undecoded')):
                with self.assertRaises((ValueError,AssertionError)):module.project([outside],scope,split,io.ALPHABET)
            for data in (raw(missing=True),raw(('?','ab')),[raw()[0].replace(b'"q":true',b'"q":true,"q":true'),raw()[1]]):
                with self.assertRaises((ValueError,AssertionError)):module.project(data,scope,split,io.ALPHABET)
    def test_count_inside_fold_negative_control_and_complete_conditional_mixture(self):
        folds=[dict(fold=j,prior_A='2/5',mu='1/100' if j==0 else '100') for j in range(5)]
        def event(complement=False):
            result={}
            for j in range(5):
                values={'FULL_PROFILE':{'A':F(1,10) if j==0 else F(4,5),'B':F(1,5) if j==0 else F(7,10)},'EMISSION_MAIN_EFFECT':{'A':F(2,5) if j==0 else F(1,100),'B':F(3,10) if j==0 else F(1,50)}}
                result[str(j)]={m:{c:math.log(float(1-v if complement else v)) for c,v in cs.items()} for m,cs in values.items()}
            return [dict(K=3,component_log_probabilities=result)]
        left=p.evaluate_group(event(),folds);right=o.evaluate_group(event(),folds);io.near(left,right);self.assertLess(left['gain_bits'],0)
        wrong={m:math.fsum(math.exp(f['conditional_style_log_probabilities'][m]) for f in left['folds'])/5 for m in p.MODELS};self.assertGreater(math.log(wrong[p.MODELS[0]]/wrong[p.MODELS[1]]),0)
        other=p.evaluate_group(event(True),folds)
        for m in p.MODELS:self.assertAlmostEqual(math.exp(left['conditional_visible_record_log_probabilities'][m])+math.exp(other['conditional_visible_record_log_probabilities'][m]),1.,places=14)
        self.assertAlmostEqual(sum(math.exp(v) for v in left['count_conditioned_fold_log_prior']),1.,places=14)
    def test_4096letter_forward_reverse_and_analytic_law(self):
        f=models()['ZL_EVA'][0];rng=random.Random(11790001);G=''.join(rng.choice(io.ALPHABET) for _ in range(4096));n=len(G);J=63
        for m,c in [('FULL_PROFILE','A'),('EMISSION_MAIN_EFFECT','B')]:
            law=FrozenRows(f['profiles'][c]) if m==p.MODELS[0] else TiltRows(f['global_snapshot'],f['bias_fits'][c]);ref=LineOracle(f['profiles'][c]) if m==p.MODELS[0] else TiltOracle(f['global_snapshot'],f['bias_fits'][c]);k=f['kernels']['models'][m][c];count=k['word_count_log_probabilities'][64];a=Projector(law,k).score(G,64,count);b=AuditProjector(ref,k).score(G,64,count);io.near(a,b)
            row=law.row((START,G[0]));g=math.fsum(float(row[u]) for u in io.ALPHABET);expected=math.lgamma(n)-math.lgamma(J)-math.lgamma(n-J+1)+J*math.log1p(-g)+(n-J)*math.log(g)+math.fsum(math.log(float(law.first[u])) for u in G);self.assertAlmostEqual(a['conditional_G_log_probability'],expected,delta=1e-9)
    def test_standing_scope_application_and_absent_freeze_refuse_before_reader(self):
        standing=io.load(io.STANDING);reg=dict(sources=io.SOURCES,groups=io.GROUPS,pages=io.PAGES,passes_per_file=dict(producer=1,auditor=1),qualification=dict(feasible=True),protocol_sha256='PROTO',standing_sha256='STANDING',code_freeze_sha256='CODE');app=dict(status='APPLIED_EXISTING_STANDING_HUMAN_GRANT',human_instruction=standing['human_instruction'],question_item_id=standing['question_item_id'],protected_sources=io.PROTECTED,groups=io.GROUPS,pages=io.PAGES,protocol_sha256='PROTO',standing_sha256='STANDING',code_freeze_sha256='CODE',model_source={io.MODEL:io.SOURCES[io.MODEL]})
        self.assertTrue(io.guard(reg,app,standing))
        for key,value in [('groups',io.GROUPS+['f57']),('sources',{**io.SOURCES,'OTHER':'X'}),('passes_per_file',dict(producer=2,auditor=1))]:
            with self.assertRaises(PermissionError):io.guard({**reg,key:value},app,standing)
        with self.assertRaises(PermissionError):io.guard(reg,{**app,'question_item_id':'FABRICATED_NEW_REPLY'},standing)
        with patch.object(io,'REG','data/metadata/NO_ACTUAL_E1179_FREEZE.json'),patch('tools.E1179_work.io.Reader',side_effect=AssertionError('No protected I/O')):
            with self.assertRaises(PermissionError):main()
        self.assertFalse((io.R/io.OUT).exists())
    def test_actual_onepass_source_marker_and_body_freeze_forbidden(self):
        with tempfile.TemporaryDirectory(dir=io.R/'tmp') as d:
            folder=Path(d);self.assertTrue(folder.resolve().is_relative_to(io.R));src=folder/'owned.gz';b=gzip.compress(b'OWNED');src.write_bytes(b);name=src.relative_to(io.R).as_posix();sources={name:hashlib.sha256(b).hexdigest()}
            with patch.object(io,'SOURCES',sources),patch.object(io,'OUT',(folder/'out').relative_to(io.R).as_posix()):
                r=io.Reader('producer',dict(sources=sources));self.assertEqual(r.buffer(name),b)
                with self.assertRaises(PermissionError):r.buffer(name)
                with self.assertRaises(FileExistsError):io.Reader('producer',dict(sources=sources))
                with self.assertRaises(PermissionError):io.check(sources)
    def test_support_precedes_effects_and_strict_resampling_decision(self):
        scope,split=scope_split();outputs={}
        with patch('tools.E1179_work.Projector',side_effect=AssertionError('No score before support')):
            result=evaluate(models(),{v:iter(raw()) for v in io.VIEWS},scope,split,False,lambda path,x:outputs.update({path:x}),lambda:None,lambda x:None)
        self.assertEqual(result['outcome'],'UNASSESSABLE_SUPPORT');self.assertEqual(result['configurations'],[])
        gs=[dict(gain_bits=x,glyphs=7) for x in [-2,0,4,6]];io.near(p.bootstrap(gs,1179000),o.bootstrap(gs,1179000));yes=dict(mean=.006,low=.001,high=.01);no=dict(mean=-.006,low=-.01,high=-.001)
        self.assertEqual(p.decision([yes,yes]),'CONTEXT_TAIL_SPACE_TRANSPORT_SUPPORTED');self.assertEqual(p.decision([no,no]),'EMISSION_TAIL_SPACE_TRANSPORT_SUPPORTED');self.assertEqual(p.decision([yes,no]),'TAIL_SPACE_TRANSPORT_UNRESOLVED');self.assertEqual(p.decision([{**yes,'mean':.005},yes]),'TAIL_SPACE_TRANSPORT_UNRESOLVED')

if __name__=='__main__':unittest.main()
