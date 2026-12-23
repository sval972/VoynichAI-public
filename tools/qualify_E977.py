from pathlib import Path
import sys,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E977_io as io
from tools.E977_headers_A import decide as HA
from tools.E977_headers_B import decide as HB
from tools.E977_tree_A import normalize as A,inspect_packet as PA
from tools.E977_tree_B import normalize as B,inspect_packet as PB
from tools.E977_qualification_helpers import catalogue,packet,Q,URL
from tools.E977_driver import run
from tools.E918_controller import pack
root=Q+'/core';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
good=[['Content-Type','application/json']]
for name,status,headers,ready in [('default',200,good,True),('case',200,[['content-TYPE','Application/JSON; Charset=UTF-8']],True),('quoted',200,[['Content-Type','application/json; charset="utf-8"']],True),('missing',200,[],False),('HTML',200,[['Content-Type','text/html']],False),('Latin1',200,[['Content-Type','application/json; charset=iso-8859-1']],False),('status',302,good,False),('boolstatus',True,good,False),('duplicatetype',200,good*2,False),('duplicatecharset',200,[['Content-Type','application/json; charset=utf-8; charset=utf-8']],False),('badcharset',200,[['Content-Type','application/json; charset*=utf-8']],False),('fold',200,[['Content-Type','application/json\r\n']],False),('badname',200,[['Bad Name','x']],False),('gzip',200,good+[['Content-Encoding','gzip']],False),('chunks',200,good+[['Transfer-Encoding','chunked']],True),('bothlengths',200,good+[['Transfer-Encoding','chunked'],['Content-Length','1']],False),('duplength',200,good+[['Content-Length','1'],['Content-Length','1']],False),('negativelength',200,good+[['Content-Length','-1']],False),('floatlength',200,good+[['Content-Length','1.0']],False),('caplength',200,good+[['Content-Length',str(2**20+1)]],False),('maxlength',200,good+[['Content-Length',str(2**20)]],True),('too_many_headers',200,[['X','x']]*513,False)]:
 a=HA(status,headers);b=HB(status,headers);assert a==b and(a['status']=='HEADER_READY')is ready,name;cases.append('header_'+name)
def metadata(name,v,want=None,bad=False,encoded=False):
 raw=v if encoded else json.dumps(v,ensure_ascii=False).encode('utf8');outputs=[]
 for fn in [A,B]:
  try:outputs.append(fn(raw))
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):outputs.append(None)
 assert outputs[0]==outputs[1],name
 if bad:assert outputs[0]is None,name
 else:assert outputs[0]is not None and outputs[0]['prediction_pass']is want,name
 cases.append('metadata_'+name);return outputs[0]
metadata('positive',catalogue(),True);metadata('truncated',catalogue(True),False)
v=catalogue();v['tree']=[];assert metadata('empty complete',v,True)['returned_nodes']==0
def node(path='owned.txt',kind='blob',mode='100644',size=13,h='2'*40):
 d=dict(path=path,mode=mode,type=kind,sha=h,url='https://api.github.com/repos/danielgaskell/voynich/git/'+{'tree':'trees','blob':'blobs','commit':'commits'}[kind]+'/'+h)
 if size is not None:d['size']=size
 return d
for kind,mode,size in [('tree','040000',None),('tree','040000',0),('blob','100644',0),('blob','100755',13),('blob','120000',4),('commit','160000',None),('commit','160000',0)]:
 v=catalogue();v['tree']=[node(kind=kind,mode=mode,size=size)];metadata('type '+kind+mode+str(size),v,True)
v=catalogue();v['tree']=[node('dir','tree','040000',None),node('dir/a.txt'),node('b.txt')];p=metadata('parent and reused SHA',v,True);assert p['duplicate_SHA1_references']==2 and p['ordinary_blob_nodes']==2
v['tree'].reverse();assert metadata('order preserved',v,True)['human_nodes'][0]['path']=='b.txt'
for n in [80,81,4096,4097]:
 v=catalogue();v['tree']=[node('f'+str(i)+'.txt')for i in range(n)];p=metadata('node cap '+str(n),v,True if n<=4096 else None,bad=n>4096)
 if n<=4096:assert len(p['human_nodes'])==min(n,80) and p['human_omitted_nodes']==max(0,n-80)
for name,path,okay in [('unicode','é🙂.txt',True),('dotfile','.gitignore',True),('maxpath','x'*1024,True),('empty','',False),('absolute','/x',False),('trailing','x/',False),('backslash','x\\y',False),('dot','./x',False),('dotdot','x/../y',False),('emptycomponent','x//y',False),('overpath','x'*1025,False),('control','x\ny',False),('DEL','x\x7fy',False)]:
 v=catalogue();v['tree'][0]['path']=path;metadata('path '+name,v,True if okay else None,bad=not okay)
for name,edit in [('root bool SHA',lambda v:v.update(sha=True)),('root upper SHA',lambda v:v.update(sha='A'*40)),('root URL',lambda v:v.update(url='https://owned.invalid/')),('root extra',lambda v:v.update(extra=True)),('bool truncated',lambda v:v.update(truncated=0)),('node dict',lambda v:v.update(tree={})),('node extra',lambda v:v['tree'][0].update(extra='x')),('missing size',lambda v:v['tree'][0].pop('size')),('negative size',lambda v:v['tree'][0].update(size=-1)),('bool size',lambda v:v['tree'][0].update(size=True)),('float size',lambda v:v['tree'][0].update(size=1.0)),('null size',lambda v:v['tree'][0].update(size=None)),('bad mode',lambda v:v['tree'][0].update(mode='040000')),('numeric mode',lambda v:v['tree'][0].update(mode=100644)),('unknown type',lambda v:v['tree'][0].update(type='unknown')),('bool path',lambda v:v['tree'][0].update(path=True)),('bad SHA',lambda v:v['tree'][0].update(sha='z'*40)),('SHA length',lambda v:v['tree'][0].update(sha='2'*39)),('bad node URL',lambda v:v['tree'][0].update(url='https://owned.invalid/')),('URL mismatched SHA',lambda v:v['tree'][0].update(sha='3'*40)),('duplicate path',lambda v:v['tree'].append(copy.deepcopy(v['tree'][0]))),('missing parent',lambda v:v['tree'][0].update(path='missing/child.txt'))]:
 v=catalogue();edit(v);metadata(name,v,bad=True)
v=catalogue(True);v['tree'][0]['path']='missing/child.txt';metadata('truncated parent unknown',v,False)
v=catalogue();v['tree']=[node('a'),node('a/b')];metadata('blob parent',v,bad=True)
for name,raw in [('duplicate',b'{"sha":1,"sha":2}'),('NaN',b'{"x":NaN}'),('badUTF8',b'\xff'),('BOM',b'\xef\xbb\xbf{}'),('deep',b'['*2000+b']'*2000),('bytecap',b'x'*(2**20+1))]:metadata(name,raw,bad=True,encoded=True)
v=catalogue();v['tree'][0]['path']='\ud800';metadata('surrogate',json.dumps(v).encode(),bad=True,encoded=True)

sources={}
for name,c,state,want in [('positive',{},'COMPLETE_ENTITY',True),('empty200',dict(negative=True),'COMPLETE_ENTITY',False),('transport',dict(transport=True),'TRANSPORT_ERROR',None),('http_error',dict(http_error=True,status=500),'NOT_READY_STATUS',None),('HTML',dict(headers=[['Content-Type','text/html']]),'NOT_READY_MIME',None),('URLmismatch',dict(url=URL+'/wrong'),'REPORTED_URL_MISMATCH',None),('overcap',dict(oversize=True,headers=good),'PARTIAL_ENTITY_OVER_CAP',None),('incomplete',dict(incomplete=True),'READ_ERROR',None),('read_error',dict(read_error=True),'READ_ERROR',None),('length_mismatch',dict(headers=good+[['Content-Length','999']]),'PARTIAL_ENTITY_LENGTH_MISMATCH',None),('close_error',dict(close_error=True),'COMPLETE_ENTITY',True),('refusal',dict(body_hex='7b'),'COMPLETE_ENTITY','REFUSED')]:
 source,p=packet(root+'/'+name,c);assert p['source_status']==state,(name,p['source_status']);outputs=[]
 for fn in [PA,PB]:
  try:outputs.append(fn(source))
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):outputs.append(None)
 assert outputs[0]==outputs[1],name
 if want=='REFUSED':assert outputs[0]is None
 else:assert outputs[0]is not None and outputs[0]['prediction_pass']is want,name
 sources[name]=source;cases.append('source_'+name)
bad=[];base=io.read(sources['positive'])
for i,(key,value)in enumerate([('method','HEAD'),('logical_open_calls',True),('creator_pid',0),('complete_entity_SHA256','0'*64),('complete_entity_bytes',True),('finished_utc','1900-01-01T00:00:00Z'),('no_redirect_or_link_follow',False),('source_status','UNKNOWN'),('url',URL+'/wrong')]):
 folder=root+'/bad_'+str(i);io.local(folder).mkdir();raw=io.local(sources['positive']).parent
 for f in raw.iterdir():
  if f.name!='packet.json':io.local(folder+'/'+f.name).open('xb').write(f.read_bytes())
 p=copy.deepcopy(base);p[key]=value;path=folder+'/packet.json';io.write(path,p)
 for fn in [PA,PB]:
  try:fn(path)
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):pass
  else:raise AssertionError('malformed packet accepted')
 bad.append(key)
full=[]
for name,source,want in [('positive',sources['positive'],True),('negative',sources['empty200'],False),('nonpass',sources['transport'],None),('refusal',sources['refusal'],None)]:
 a=run(source,root+'/flow_'+name+'_run',root+'/flow_'+name+'_final.json',True);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is want and a['all_owned_children_ended'];full.append(name)
partials=[]
for role in ['producer','reference']:
 for name,code,limit in [('failure','raise SystemExit(7)',20),('missing','pass',20),('deadline','import time;time.sleep(10)',.1)]:
  def owner(cmd,stem,timeout):return io.owned([io.WORKER,'-I','-S','-B','-c',code],stem,limit)if cmd[7]==role else io.owned(cmd,stem,timeout)
  label=role+'_'+name;a=run(sources['positive'],root+'/partial_'+label+'_run',root+'/partial_'+label+'_final.json',True,owner);assert a['P0']=='PARTIAL_REQUIRED_METADATA_ACTOR'and a['prediction_pass']is None and a['all_owned_children_ended'];partials.append(label)
strict=[]
for b in [b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":"\\ud800"}',b'\xff']:
 try:io.decode(b)
 except(ValueError,UnicodeError):strict.append(True)
 else:raise AssertionError('strict JSON')
try:pack([('x',1),('x',2)])
except ValueError:duplicate=True
else:raise AssertionError('duplicate final')
t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/E977_worker.py','producer',sources['positive'],root+'/standalone.json'],root+'/standalone',20);io.write(root+'/standalone_terminal.json',t);assert t['returncode']==0 and t['child_ended']and io.read(root+'/standalone.json')['status']=='COMPLETE';io.write(io.BASE+'/qualification.json',dict(status='PASS',cases=cases,malformed_packet_cases=bad,full_fresh_flows=full,both_position_real_partial_controls=partials,strict_JSON_refusals=strict,duplicate_final_refused=duplicate,standalone_success=True,owned_GET_source_contract_qualified=True,all_owned_children_ended=True,real_transport_unqualified_by_stubs=True,no_actual_request=True));print('E977 independent JSON/header/GET/metadata/fullfinal/process qualification PASS, owned fixtures only.')
