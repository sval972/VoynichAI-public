from pathlib import Path
import sys,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E979_io as io
from tools.E979_headers_A import decide as HA
from tools.E979_headers_B import decide as HB
from tools.E979_blob_csv_A import normalize as A,inspect_packet as PA
from tools.E979_blob_csv_B import normalize as B,inspect_packet as PB
from tools.E979_qualification_helpers import catalogue,packet,Q,URL,blob
from tools.E979_driver import run
from tools.E918_controller import pack
from tools.E979_runtime import qualify as qualify_runtime
root=Q+'/core';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
good=[['Content-Type','application/json']]
for name,status,headers,ready in [('default',200,good,True),('case',200,[['content-TYPE','Application/JSON; Charset=UTF-8']],True),('quoted',200,[['Content-Type','application/json; charset="utf-8"']],True),('missing',200,[],False),('HTML',200,[['Content-Type','text/html']],False),('Latin1',200,[['Content-Type','application/json; charset=iso-8859-1']],False),('status',302,good,False),('boolstatus',True,good,False),('duplicatetype',200,good*2,False),('duplicatecharset',200,[['Content-Type','application/json; charset=utf-8; charset=utf-8']],False),('badcharset',200,[['Content-Type','application/json; charset*=utf-8']],False),('fold',200,[['Content-Type','application/json\r\n']],False),('badname',200,[['Bad Name','x']],False),('gzip',200,good+[['Content-Encoding','gzip']],False),('chunks',200,good+[['Transfer-Encoding','chunked']],True),('bothlengths',200,good+[['Transfer-Encoding','chunked'],['Content-Length','1']],False),('duplength',200,good+[['Content-Length','1'],['Content-Length','1']],False),('negativelength',200,good+[['Content-Length','-1']],False),('floatlength',200,good+[['Content-Length','1.0']],False),('caplength',200,good+[['Content-Length',str(2**20+1)]],False),('maxlength',200,good+[['Content-Length',str(2**20)]],True),('too_many_headers',200,[['X','x']]*513,False)]:
 a=HA(status,headers);b=HB(status,headers);assert a==b and(a['status']=='HEADER_READY')is ready,name;cases.append('header_'+name)
def metadata(name,v,pin,want=None,bad=False,encoded=False):
 raw=v if encoded else json.dumps(v,ensure_ascii=False).encode('utf8');outputs=[]
 for fn in [A,B]:
  try:outputs.append(fn(raw,copy.deepcopy(pin)))
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):outputs.append(None)
 assert outputs[0]==outputs[1],name
 if bad:assert outputs[0]is None,name
 else:assert outputs[0]is not None and outputs[0]['prediction_pass']is want,name
 cases.append('blob_csv_'+name);return outputs[0]
def checktext(name,text,want=True,bad=False):
 payload=text.encode('utf8')if type(text)is str else text;v,pin=blob(payload);return metadata(name,v,pin,want,bad)
for name,text,want in [('positive','sample,group\nowned1,early\nowned2,public\n',True),('header only','a,b\n',False),('one data','a,b\n1,2\n',False),('two data','a,b\n1,2\n3,4\n',True),('CRLF','a,b\r\n1,2\r\n3,4\r\n',True),('CR','a,b\r1,2\r3,4\r',True),('no final newline','a,b\n1,2\n3,4',True),('quoted comma','a,b\n"x,y",z\nu,v\n',True),('escaped quote','a,b\n"x""y",z\nu,v\n',True),('quoted LF','a,b\n"x\ny",z\nu,v\n',True),('quoted CRLF','a,b\r\n"x\r\ny",z\r\nu,v\r\n',True),('literal unquoted quote','a,b\nx"y,z\nu,v\n',True),('blank records','a,b\n\n1,2\n\n3,4\n\n',True),('duplicates retained','a,b\nx,y\nx,y\n',True),('Unicode','a,b\né,🙂\nu,v\n',True),('whitespace preserved','a,b\n x , y \nu,v\n',True),('empty field','a,b\n,2\n3,\n',True),('quoted empty','a,b\n"",2\n3,""\n',True),('case distinct header','a,A\nx,y\nu,v\n',True)]:checktext(name,text,want)
for name,text in [('empty',''),('blank header','\na,b\n'),('one column','a\nx\ny\n'),('empty header name',',b\nx,y\n'),('duplicate header','a,a\nx,y\n'),('ragged','a,b\nx,y,z\n'),('short','a,b\nx\n'),('unclosed quote','a,b\n"x,y\n'),('bad postquote','a,b\n"x"z,y\n'),('space postquote','a,b\n"x" ,y\n'),('BOM','\ufeffa,b\nx,y\n'),('NUL','a,b\nx,\0\n'),('bad UTF8',b'a,b\nx,\xff\n')]:checktext(name,text,bad=True)
for n in [256,257]:checktext('record cap '+str(n),'a,b\n'+('x,y\n'*(n-1)),bad=n>256)
for n in [16,17]:checktext('column cap '+str(n),','.join('h'+str(i)for i in range(n))+'\n'+','.join('v'for i in range(n))+'\n',want=False,bad=n>16)
for n in [256,257]:checktext('field cap '+str(n),'a,b\n'+'x'*n+',y\n',want=False,bad=n>256)
v,pin=blob(b'a,b\n1,2\n3,4\n');metadata('known pin',v,pin,True)
w=copy.deepcopy(v);w['content']=' \t\r\n'.join(w['content']);metadata('ASCII base64 whitespace',w,pin,True)
for name,mut in [('SHA mismatch',lambda x:x.update(sha='0'*40)),('URL mismatch',lambda x:x.update(url='https://owned.invalid/')),('bool size',lambda x:x.update(size=True)),('wrong size',lambda x:x.update(size=x['size']+1)),('extra key',lambda x:x.update(extra='x')),('missing key',lambda x:x.pop('node_id')),('empty node',lambda x:x.update(node_id='')),('big node',lambda x:x.update(node_id='x'*513)),('bool node',lambda x:x.update(node_id=True)),('wrong encoding',lambda x:x.update(encoding='utf8')),('nonstring content',lambda x:x.update(content=False)),('base64 alphabet',lambda x:x.update(content='!'+x['content'][1:])),('base64 Unicode space',lambda x:x.update(content=x['content']+'\u00a0')),('base64 extra padding',lambda x:x.update(content=x['content']+'=')),('base64 truncated encoding',lambda x:x.update(content=x['content'][:-1])),('base64 middle pad',lambda x:x.update(content='='+x['content'][1:])),('changed bytes',lambda x:x.update(content='A'+x['content'][1:]))]:
 w=copy.deepcopy(v);mut(w);metadata(name,w,pin,bad=True)
v,pin=blob(b'a,b\n1,2\n3,4');w=copy.deepcopy(v);alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';chars=list(w['content']);assert chars[-1]=='='and chars[-2]!='=';chars[-2]=alphabet[alphabet.index(chars[-2])+1];w['content']=''.join(chars);metadata('noncanonical low padding bits',w,pin,bad=True)
for name,edit in [('wrong target',lambda x:x.update(blob_SHA1='0'*40)),('bool pin size',lambda x:x.update(bytes=True)),('bad pin SHA',lambda x:x.update(blob_SHA1='z'*40)),('missing pin',lambda x:x.pop('bytes')),('extra pin',lambda x:x.update(extra=1))]:
 p=copy.deepcopy(pin);edit(p);metadata(name,v,p,bad=True)
for name,raw in [('duplicate JSON',b'{"sha":1,"sha":2}'),('NaN',b'{"x":NaN}'),('invalidUTF8',b'\xff'),('JSON BOM',b'\xef\xbb\xbf{}'),('deep',b'['*2000+b']'*2000),('bytecap',b'x'*(2**20+1))]:metadata(name,raw,pin,bad=True,encoded=True)
w=copy.deepcopy(v);w['node_id']='\ud800';metadata('surrogate',json.dumps(w).encode(),pin,bad=True,encoded=True)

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
t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/E979_worker.py','producer',sources['positive'],root+'/standalone.json'],root+'/standalone',20);io.write(root+'/standalone_terminal.json',t);assert t['returncode']==0 and t['child_ended']and io.read(root+'/standalone.json')['status']=='COMPLETE';io.write(io.BASE+'/qualification.json',dict(status='PASS',runtime_qualification=qualify_runtime(),cases=cases,malformed_packet_cases=bad,full_fresh_flows=full,both_position_real_partial_controls=partials,strict_JSON_refusals=strict,duplicate_final_refused=duplicate,standalone_success=True,owned_GET_source_contract_qualified=True,all_owned_children_ended=True,real_transport_unqualified_by_stubs=True,no_actual_request=True));print('E979 independent JSON/header/GET/metadata/fullfinal/process qualification PASS, owned fixtures only.')
