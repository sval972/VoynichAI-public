from pathlib import Path
import sys,copy,io as bytesio,http.client,unittest.mock as mock
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1084_io as io
from tools.E1084_transport import acquire
from tools.E1084_acquisition_check import check as receipt
root=io.BASE+'/qualification/independent_acquisition';io.local(root).mkdir(parents=True,exist_ok=False);s=io.read(io.SPEC);checks=0
class Sock:
    def __init__(self,data):self.f=bytesio.BytesIO(data)
    def makefile(self,*a,**k):return self.f
class Opener:
    def __init__(self,r):self.r=r
    def open(self,*a,**k):return self.r
for i,mime in enumerate([b'text/html',b'text/html; charset=utf-8',b'TEXT/HTML; charset="UTF-8"']):
    folder=root+'/case_'+str(i);io.local(folder+'/raw').mkdir(parents=True);spec=dict(s,raw_root=folder+'/raw');specpath=folder+'/spec.json';io.write(specpath,spec)
    r=http.client.HTTPResponse(Sock(b'HTTP/1.1 200 OK\r\nContent-Type: '+mime+b'\r\nContent-Length: 2\r\n\r\nAB'));r.begin();r.url=s['url'];meta=acquire(spec,io.local(spec['raw_root']+'/retained_entity.bin'),Opener(r),lambda:0)
    plan=dict(cmd='OWNED_SOURCE_COMMAND',sandbox_permissions='require_escalated');chain=dict(invocations=[dict(tool='exec_command',args=plan,result=dict(output='OWNED\n',exit_code=0))])
    io.write(folder+'/source_original_tool_chain.json',chain)
    original_read=io.read;current=[meta]
    def read_override(p):
        if p==folder+'/acquisition.json':return current[0]
        if p=='data/metadata/E1084_source_tool_arguments.json':return plan
        return original_read(p)
    with mock.patch.object(io,'BASE',folder),mock.patch.object(io,'SPEC',specpath),mock.patch.object(io,'read',side_effect=read_override),mock.patch.object(io,'guard',return_value={'OWNED_ONLY':True}):
        assert receipt()['entity_admitted'];checks+=1
        negatives=[]
        for key,value in [('logical_open_calls',2),('requested_url','https://owned.invalid/wrong'),('reported_url','https://owned.invalid/wrong'),('status',201),('explicit_read_calls',-1),('header_pairs',[('Content-Type','application/json')]),('header_pairs',[('Content-Type','text/html; charset=latin1')]),('header_pairs',[('Content-Type','text/html; charset=utf8')]),('header_pairs',[('Content-Type','text/html; charset=utf-8; x=y')])]:
            v=copy.deepcopy(meta);v[key]=value;negatives.append(v)
        for key,value in [('sha256','0'*64),('retained_bytes',3),('eof_seen',False),('complete',False),('termination','error'),('error_graphs',[{}]),('late_returned_chunk_or_EOF',True),('body_elapsed_seconds',20),('declared_length_matches',False),('read_api','HTTPResponse.read'),('unclassified_error_fragments_appended_to_entity',True)]:
            v=copy.deepcopy(meta);v['entity'][key]=value;negatives.append(v)
        for bad in negatives:
            current[0]=bad
            try:receipt();accepted=True
            except Exception:accepted=False
            assert not accepted;checks+=1
    io.write(folder+'/owned_qualification_record.json',dict(owned_fixture=True,admitted_meta=meta,negative_mutations=len(negatives),actual_network_requests=0,context_guard_mocked_ONLY_in_owned_qualifier=True))
io.write('data/metadata/E1084_acquisition_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,actual_independent_check_function_exercised=True,valid_HTML_MIME_forms=3,owned_only_dependency_injection=True,production_checker_unchanged=True,new_source_GETs=0,bindings={p:io.sha(p)for p in ['tools/qualify_E1084_acquisition_OP.py','tools/E1084_acquisition_check.py','tools/E1084_context.py','tools/E1084_transport.py']}));print('E1084 real independent retention/MIME checker owned positive/mutation controls PASS; zero network GETs.')
