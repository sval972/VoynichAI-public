from pathlib import Path
import sys,copy,json,hashlib,urllib.error
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E987_io as io
from tools.E987_content_A import normalize as A,inspect_problem as IA
from tools.E987_content_B import normalize as B,inspect_problem as IB
from tools.E987_headers_A import decide as HA
from tools.E987_headers_B import decide as HB
from tools.E987_packet import load
from tools.E987_qualification_helpers import blob,packet,inputs,fresh,API
from tools.E987_report import qualify as report
from tools.E987_runtime import qualify as runtime
from tools.E987_driver import run
from tools.E987_view import project
root=io.BASE+'/qualification/core_v2';io.local(root).mkdir(parents=True,exist_ok=False);tests=[]
def check(name,payload=b'owned',edit=None,raw=None,bad=False):
 obj=blob(payload);pin=dict(blob_SHA1=obj['sha'],bytes=len(payload))
 if edit:edit(obj)
 entity=json.dumps(obj).encode()if raw is None else raw;values=[]
 for fn in [A,B]:
  try:values.append(fn(entity,pin))
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):values.append(None)
 assert values[0]==values[1],name
 assert(values[0]is None)==bad,name;tests.append(name);return values[0]
for payload,expected in [(b'',dict(scalars=0,BOM_present=False,CRLF=0,LF=0,CR=0,HT=0,LF_segments=1,empty_LF_segments=1,nonempty_LF_segments=0,terminal_LF=False)),(b'a\r\nb\rc\n\t\n',dict(scalars=9,BOM_present=False,CRLF=1,LF=2,CR=1,HT=1,LF_segments=4,empty_LF_segments=1,nonempty_LF_segments=3,terminal_LF=True)),('\ufeffA\n'.encode(),dict(scalars=3,BOM_present=True,CRLF=0,LF=1,CR=0,HT=0,LF_segments=2,empty_LF_segments=1,nonempty_LF_segments=1,terminal_LF=True))]:
 v=check('hand format '+str(len(tests)),payload);assert v['format']==expected and v['format_pass']
v=check('combining Unicode','é e\u0301'.encode());assert v['format']['scalars']==4
v=check('NUL retained identity',b'\0');assert not v['format_pass']and v['NUL_present']and v['Git_blob_ID_verified']
v=check('bad UTF8 retained identity',b'\xff');assert not v['UTF8_valid']and not v['format_pass']and v['format']is None and v['Git_blob_ID_verified']
v=check('base64 permitted ASCII whitespace',edit=lambda o:o.update(content=' \t\r\n'+o['content']+'\n'));assert v['ASCII_base64_whitespace_removed']==5
for name,edit in [('wrong sha',lambda o:o.update(sha='0'*40)),('wrong bytes',lambda o:o.update(size=1)),('bool size',lambda o:o.update(size=True)),('wrong URL',lambda o:o.update(url='https://owned.invalid/')),('extra key',lambda o:o.update(extra=0)),('missing node',lambda o:o.pop('node_id')),('empty node',lambda o:o.update(node_id='')),('long node',lambda o:o.update(node_id='x'*513)),('wrong encoding',lambda o:o.update(encoding='utf8')),('bad alphabet',lambda o:o.update(content='!!!!')),('bad length',lambda o:o.update(content='AAA')),('middle padding',lambda o:o.update(content='AA==AAAA')),('non ASCII whitespace',lambda o:o.update(content=o['content']+'\u00a0')),('surrogate',lambda o:o.update(node_id='\ud800'))]:check(name,edit=edit,bad=True)
check('noncanonical pad bits',b'f',edit=lambda o:o.update(content='Zh=='),bad=True)
check('wrong payload identity',edit=lambda o:o.update(content='YQ==',size=1),bad=True)
for name,raw in [('duplicate JSON',b'{"sha":1,"sha":2}'),('nonfinite',b'{"sha":NaN}'),('BOM JSON',b'\xef\xbb\xbf{}'),('invalid entity UTF8',b'\xff'),('deep JSON',b'['*2000+b']'*2000),('over cap',b'x'*131073)]:check(name,raw=raw,bad=True)
o=blob(b'owned');encoded=json.dumps(o).encode();check('exact entity cap',raw=b' '*(131072-len(encoded))+encoded)
for n in [0,131072,131073]:
 pairs=[['Content-Type','application/json'],['Content-Length',str(n)]];assert HA(200,pairs)==HB(200,pairs);assert(HA(200,pairs)['status']=='HEADER_READY')==(n<=131072);tests.append('header length '+str(n))
for pairs,status in [([['Content-Type','application/json'],['Content-Type','application/json']],200),([['Content-Type','text/html']],200),([['Content-Type','application/json'],['Content-Encoding','gzip']],200),([['Content-Type','application/json'],['Transfer-Encoding','chunked'],['Content-Length','1']],200),([['Content-Type','application/json;charset=latin1']],200),([['Content-Type','application/json']],302),([['Content-Type','application/json; charset="utf-8"']],200),([['Content-Type','application/json; charset*=utf-8']],200),([['x','\r']],200)]:assert HA(status,pairs)==HB(status,pairs);tests.append('header decision '+str(len(tests)))
request_tests=[]
for name,kwargs,want in [('ready',{},'COMPLETE_ENTITY'),('transport',dict(transport=True),'TRANSPORT_ERROR'),('redirect',dict(status=302),'NOT_READY_STATUS'),('wrong URL',dict(response_url='https://owned.invalid/'),'REPORTED_URL_MISMATCH'),('partial',dict(partial=True),'READ_ERROR'),('overflow',dict(body=b'x'*131073,headers=[['Content-Type','application/json']]),'PARTIAL_ENTITY_OVER_CAP'),('length mismatch',dict(headers=[['Content-Type','application/json'],['Content-Length','1']]),'PARTIAL_ENTITY_LENGTH_MISMATCH'),('close error',dict(close_error=True),'COMPLETE_ENTITY'),('header overcap',dict(raw_header=b'x'*(2**20+1)),'HEADER_CAPTURE_OVER_CAP')]:
 folder=root+'/request_'+str(len(request_tests));pin,p,response=packet(folder,**kwargs);assert p['source_status']==want;loaded,_=load(folder+'/packet.json',API+pin['blob_SHA1']);assert loaded==p
 if name in ['redirect','wrong URL','header overcap']:assert response.read_calls==0
 if name=='close error':assert p['close_error_type']=='OSError'
 if name=='header overcap':assert p['header_capture_truncated']and p['header_full_bytes']==2**20+1
 request_tests.append(name)
flows=[]
for kind,want in [('positive',True),('negative',False),('refusal',None),('nonpass',None)]:
 folder=root+'/full_'+kind;c,src,out,dest=inputs(folder,kind);fresh(c,folder+'/entry');a=io.read(dest);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is want and a['all_owned_children_ended'];assert len(project(a))<=4096;flows.append(kind)
# Missing source has precedence over the other object's observed format failure.
c,src,out,dest=inputs(root+'/mixed','negative');s=io.read(src);p=root+'/mixed/private/1/packet.json';v=io.read(p);v['source_status']='TRANSPORT_ERROR';v['response_status']=None;v['response_url']=None;v['header_pairs']=[];v['header_decision']=HA(None,[]);v['complete_entity_bytes']=v['complete_entity_SHA256']=v['header_representation_SHA256']=None;v['header_full_bytes']=v['header_full_SHA256']=None;v['read_call_returned_bytes']=False;v['error_type']='URLError';v['error_message']='owned';io.local(root+'/mixed/private/1/entity.bin').unlink();io.local(root+'/mixed/private/1/headers.bin').unlink();io.local(p).write_text(json.dumps(v),encoding='utf8')
assert IA(s,root+'/mixed/A.json')==IB(s,root+'/mixed/B.json');assert IA(s,root+'/mixed/A_second_owned.json')['prediction_pass']is None
partials=[]
for role in ['producer','reference']:
 for kind,code,limit in [('failure','raise SystemExit(7)',20),('missing','pass',20),('deadline','import time;time.sleep(10)',.1)]:
  folder=root+'/partial_'+role+'_'+kind;c,src,out,dest=inputs(folder)
  def owner(command,stem,timeout):return io.owned([io.WORKER,'-I','-S','-B','-c',code],stem,limit)if command[7]==role else io.owned(command,stem,timeout)
  a=run(src,out,dest,True,owner);assert a['P0']=='PARTIAL_REQUIRED_METADATA_ACTOR'and a['prediction_pass']is None and a['all_owned_children_ended'];partials.append(role+'_'+kind)
folder=root+'/disagreement';c,src,out,dest=inputs(folder)
def changed(command,stem,timeout):
 t=io.owned(command,stem,timeout)
 if command[7]=='producer':p=io.local(command[-1]);v=io.read(command[-1]);v['projection']['P1']='OWNED_DISAGREEMENT';p.write_text(json.dumps(v),encoding='utf8')
 return t
a=run(src,out,dest,True,changed);assert a['P0']=='NOT_READY_ACTOR_DISAGREEMENT'and a['prediction_pass']is None
io.write(io.BASE+'/qualification_v2.json',dict(status='PASS',content_and_header_tests=tests,source_request_tests=request_tests,fresh_full_outer_flows=flows,missing_source_precedence_verified=True,real_both_position_partial_controls=partials,real_actor_disagreement=True,report_qualification=report(),runtime_qualification=runtime(),metadata_views_within4096=True,all_owned_children_ended=True,no_actual_source_request=True))
print('E987 owned identity/base64/UTF8/format/request/partial/outer/report qualification PASS; no actual requests.')
