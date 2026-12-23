from pathlib import Path
import sys,copy,itertools,io as bytesio,http.client
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1081_io as io
from tools.E1081_pair_decision import decide
from tools.E1081_pair_reference import verify
from tools.E1081_acquisition_check import check as retention
from tools.E1081_transport import acquire
root=io.BASE+'/qualification_pair';io.local(root).mkdir(parents=True,exist_ok=False);s=io.read(io.SPEC);checks=0
def check(v):
    global checks
    assert v;checks+=1
def make(role,kind,h):
    meta=dict(body_status='COMPLETE'if kind!='transfer_refusal'else'HEADER_OR_STATUS_REFUSAL',entity=None if kind=='transfer_refusal'else dict(sha256=h*64,retained_bytes=10))
    yes=kind=='pass';audit=dict(P0='PASS_SCOPED_PROVENANCE',status='TWO_DECODER_CONTRACT_PASS'if yes else'OWNED_REFUSAL',primary=True if yes else None,complete_common_contracts_identical=True if kind!='transfer_refusal'else None,common=dict(format='JPEG',dimensions=[16,12],frame_count=1,admitted=True)if yes else None,all_owned_children_ended=True,source_identity_after=True)
    return dict(role=role,acquisition=meta,audit=audit)
for left,right,same in itertools.product(['pass','decode_refusal','transfer_refusal'],['pass','decode_refusal','transfer_refusal'],[False,True]):
    rows=[make('ENGLISH',left,'a'),make('CHARACTERY',right,'a'if same else'b')];result=decide(rows);check(verify(rows,result));check((result['primary']is True)==(left==right=='pass'and not same));check(len(result['target_summaries'])==2)
    for key,value in [('primary',False),('status','WRONG'),('distinct_retained_source_bytes','YES')]:
        bad=copy.deepcopy(result);bad[key]=value
        try:verify(rows,bad);accepted=True
        except Exception:accepted=False
        check(not accepted)
rows=[make('ENGLISH','pass','a'),make('CHARACTERY','pass','b')];result=decide(rows)
expected=dict(P0='PASS_SCOPED_PROVENANCE',status='FIXED_PAIR_TWO_DECODER_CONTRACTS_PASS',primary=True,target_summaries=[dict(role=r,body_status='COMPLETE',decoder_status='TWO_DECODER_CONTRACT_PASS',primary=True,complete_common_contracts_identical=True,common=dict(format='JPEG',dimensions=[16,12],frame_count=1,admitted=True),source_bytes=10,source_SHA256=h*64)for r,h in [('ENGLISH','a'),('CHARACTERY','b')]],distinct_retained_source_bytes=True)
check(result==expected);io.write(root+'/whole_common_decision_oracle.json',expected)
for role in [0,1]:
    for key,value in [('P0','PARTIAL'),('all_owned_children_ended',False),('source_identity_after',False)]:
        bad=copy.deepcopy(rows);bad[role]['audit'][key]=value
        for fn in [lambda:decide(bad),lambda:verify(bad,result)]:
            try:fn();accepted=True
            except Exception:accepted=False
            check(not accepted)
for bad in [rows[::-1],rows[:1],rows+rows[:1]]:
    try:decide(bad);accepted=True
    except Exception:accepted=False
    check(not accepted)
class Sock:
    def __init__(self,data):self.f=bytesio.BytesIO(data)
    def makefile(self,*args,**kwargs):return self.f
class Opener:
    def __init__(self,r):self.r=r
    def open(self,req,timeout):return self.r
for index,t in enumerate(s['targets']):
    folder=root+'/retention_'+str(index);io.local(folder).mkdir();target=dict(t,raw_root=folder);url=t['url'];r=http.client.HTTPResponse(Sock(b'HTTP/1.1 200 OK\r\nContent-Type: image/jpeg\r\nContent-Length: 2\r\n\r\nAB'));r.begin();r.url=url
    meta=acquire(dict(s,**t),io.local(folder+'/retained_entity.bin'),Opener(r),lambda:0);check(retention(meta,target,s)['entity_admitted'])
    for key,value in [('logical_open_calls',2),('requested_url','https://owned.invalid/wrong'),('reported_url','https://owned.invalid/wrong'),('explicit_read_calls',-1),('header_pairs',[('Content-Type','image/jpeg; charset=utf-8')])]:
        bad=copy.deepcopy(meta);bad[key]=value
        try:retention(bad,target,s);accepted=True
        except Exception:accepted=False
        check(not accepted)
    for key,value in [('sha256','f'*64),('retained_bytes',3),('eof_seen',False),('complete',False),('late_returned_chunk_or_EOF',True),('body_elapsed_seconds',20),('error_graphs',[{}]),('declared_length_matches',False)]:
        bad=copy.deepcopy(meta);bad['entity'][key]=value
        try:retention(bad,target,s);accepted=True
        except Exception:accepted=False
        check(not accepted)
    emptyfolder=root+'/header_refusal_'+str(index);io.local(emptyfolder).mkdir();target=dict(t,raw_root=emptyfolder);m=dict(logical_open_calls=1,requested_url=url,entity=None,explicit_read_calls=0,body_status='HEADER_OR_STATUS_REFUSAL');check(retention(m,target,s)['entity_admitted']is False)
check(io.network_runtime()==io.read('data/metadata/E1081_owned_preflight_manifest.json')['network_runtime_files'])
from tools.E1081_preflight import validate
check(validate())
paths=['tools/E1081_pair_decision.py','tools/E1081_pair_reference.py','tools/E1081_acquisition_check.py','tools/E1081_transport.py','tools/qualify_E1081_pair_OP.py',root+'/whole_common_decision_oracle.json','data/metadata/E1081_owned_preflight_manifest.json']
io.write('data/metadata/E1081_pair_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,joint_matrix_cases=18,actual_source_requests=0,bindings={p:io.sha(p)for p in paths}));print('E1081 independent whole-pair oracle, both target outcomes and retention guards PASS; zero source requests.')
