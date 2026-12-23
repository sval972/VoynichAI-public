import unittest,json,copy,tempfile
from pathlib import Path
from unittest.mock import patch
from src.statistics.prefix_count_transport import project
from src.statistics.prefix_count_authority import require_application,PROJECTION
from tools import E1164_io as io

def fixtures():
    scope=dict(groups=['f13'],pages=['f13r']);split={'f13':dict(split='validation',pages=['f13r'])}
    def rec(source,index,base,q=False):
        return dict(source_index=source,locus=f'f13r.{source}',index=index,page='f13r',group='f13',base=base,role='unused',q=q,y=False,excluded=base==[],analysis_role='validation')
    values=[rec(0,1,[],True),rec(0,2,['x']),rec(1,1,['x','x']),rec(1,2,['x']),rec(1,3,['x'])]
    def encoded(v):return json.dumps(v,separators=(',',':')).encode()+b'\n'
    return scope,split,values,encoded

def authority():
    grant=io.load(io.GRANT);p=dict(**{k:grant[k] for k in ('sources','groups','pages')},protocol_sha256='p',projection=PROJECTION,producer_passes_per_file=1,auditor_passes_per_file=1)
    a=dict(status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',**{k:p[k] for k in ('sources','groups','pages','protocol_sha256','projection','producer_passes_per_file','auditor_passes_per_file')},standing_grant_sha256='g',code_freeze_sha256='c',model_freeze_sha256='m')
    return p,grant,a

class TestTransport(unittest.TestCase):
    def test_q_only_metadata_counts_unused_body_canary(self):
        scope,split,values,enc=fixtures();raw=[]
        for v in values:
            b=enc(v)
            if v['index']!=1:b=b.split(b'"base":',1)[0]+b'"base":UNPARSEABLE_SPELLING_CANARY\n'
            raw.append(b)
        a=project(iter(raw),scope,split);self.assertEqual(a,project(iter(raw),scope,split,True))
        self.assertEqual([(r['K'],r['L2']) for r in a['rows']],[(3,1),(4,2)])
        self.assertEqual(a['spelling_records_decoded'],2);self.assertEqual(a['occurrence_metadata_records'],5)
        self.assertEqual([r['original_derived_end_exclusive'] for r in a['rows']],[2,5])
        self.assertTrue(all(r['fold'] is None and r['analysis_role']=='validation' for r in a['rows']))

    def test_malformed_targets_and_index_gaps(self):
        scope,split,values,enc=fixtures()
        for key,val in [('analysis_role','train'),('q',1),('excluded',False),('base',['xx'])]:
            bad=copy.deepcopy(values);bad[0][key]=val
            for audit in (False,True):
                with self.assertRaises((AssertionError,ValueError)):project(map(enc,bad),scope,split,audit)
        for audit in (False,True):
            with self.assertRaises((AssertionError,ValueError)):project(map(enc,values[1:]),scope,split,audit)
        bad=copy.deepcopy(values);bad[1]['index']=3
        for audit in (False,True):
            with self.assertRaises((AssertionError,ValueError)):project(map(enc,bad),scope,split,audit)

    def test_scope_before_spelling_decode(self):
        scope,split,values,enc=fixtures();bad=copy.deepcopy(values);bad[0]['page']='f57r';bad[0]['locus']='f57r.0'
        with patch('src.statistics.prefix_count_transport.json.loads',side_effect=AssertionError('Body decode forbidden')):
            for audit in (False,True):
                with self.assertRaises(ValueError):project(map(enc,bad),scope,split,audit)

    def test_standing_application_exact_and_narrow(self):
        p,g,a=authority();self.assertTrue(require_application(p,g,'g','c','m',a))
        for obj,key,val in [(a,'status','APPROVED_BY_HUMAN'),(a,'projection','other'),(a,'code_freeze_sha256','wrong'),(p,'producer_passes_per_file',2),(g,'human_instruction','auto-approved')]:
            original=obj[key];obj[key]=val
            with self.assertRaises(PermissionError):require_application(p,g,'g','c','m',a)
            obj[key]=original
        for key in ('groups','pages','sources'):
            changed=copy.deepcopy(p);changed[key]=[] if key!='sources' else {}
            with self.assertRaises(PermissionError):require_application(changed,g,'g','c','m',a)
        with self.assertRaises(PermissionError):require_application(p,g,'g','c','m',None)

    def test_exclusive_marker_no_second_source_access(self):
        p,g,a=authority()
        with tempfile.TemporaryDirectory(dir=io.R/'tmp') as d:
            rel=Path(d).relative_to(io.R).as_posix();io.marker(rel,'producer','ZL_EVA',p)
            with patch.object(Path,'read_bytes',side_effect=AssertionError('No duplicate I/O')):
                with self.assertRaises(FileExistsError):io.marker(rel,'producer','ZL_EVA',p)
            with self.assertRaises(ValueError):io.marker(rel,'third','ZL_EVA',p)
