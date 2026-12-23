from pathlib import Path
import sys,copy,json,hashlib
from email.message import Message
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E923_io as io
from tools.E923_headers import gate as A
from tools.E923_headers_reference import gate as B
from tools.E923_request import capture,body
from tools.E923_producer import normalize as C
from tools.E923_reference import normalize as D
from tools.E923_claims import check as CA
from tools.E923_claims_reference import check as CB
from tools.E923_driver import run
from tools.prepare_E923_reading import render
from tools.E844_io import owned,WORKER,decode
root=io.BASE+'/qualification';io.local(root).mkdir(parents=True,exist_ok=False)
base=dict(status=200,resolved_url=io.URL,headers=[['Content-Type','text/html']],parsed_not_wire_octets=True);cases=[]
def header(name,mut=None,eligible=True,decoder='utf-8-sig'):
 p=copy.deepcopy(base)
 if mut:mut(p)
 a=A(p);b=B(p);assert a==b,name;assert a['eligible']is eligible,name
 if eligible:assert a['decoder']==decoder,name
 cases.append(name)
header('explicit_html_default')
for literal,codec in [('UTF-8','utf-8-sig'),('us-ascii','ascii'),('ISO-8859-1','iso8859-1'),('windows-1252','cp1252')]:
 for quoted in [False,True]:
  value='"'+literal+'"'if quoted else literal
  header('charset_'+literal+str(quoted),lambda p,v=value:p.update(headers=[['Content-Type',' Text/HTML ; charset = '+v+' ']]),decoder=codec)
for value in ['application/zip','image/png','text/plain','text/html, image/png','text/html; charset=utf-16','text/html; charset=utf-8; x=y','text/html; x=y','text/html; charset="utf-8','text/html; charset=utf8','text/html\u00a0','text/html; charset=""']:
 header('refuse_type_'+repr(value),lambda p,v=value:p.update(headers=[['Content-Type',v]]),False)
for key,value in [('Content-Type','text/html'),('Content-Length','0'),('Content-Encoding','identity'),('Transfer-Encoding','chunked')]:
 header('duplicate_'+key,lambda p,k=key,v=value:p['headers'].extend([[k,v],[k.lower(),v]]),False)
for name,mut in [('missing_type',lambda p:p.update(headers=[])),('status',lambda p:p.update(status=302)),('bool_status',lambda p:p.update(status=True)),('URL',lambda p:p.update(resolved_url=io.URL+'/')),
 ('gzip',lambda p:p['headers'].append(['Content-Encoding','gzip'])),('transfer',lambda p:p['headers'].append(['Transfer-Encoding','identity'])),('negative_length',lambda p:p['headers'].append(['Content-Length','-1'])),
 ('length_space',lambda p:p['headers'].append(['Content-Length',' 0'])),('unicode_length',lambda p:p['headers'].append(['Content-Length','\u0660'])),('long_length',lambda p:p['headers'].append(['Content-Length','0'*21])),
 ('oversize',lambda p:p['headers'].append(['Content-Length',str(io.CAP+1)])),('headercap',lambda p:p.update(headers=p['headers']+[['X','x']]*256)),('valuecap',lambda p:p['headers'].append(['X','x'*8193])),
 ('CRLF',lambda p:p['headers'].append(['X','a\rb'])),('NUL',lambda p:p['headers'].append(['X','a\x00b'])),('nonascii_name',lambda p:p['headers'].append(['\u00e9','x'])),('bad_pair',lambda p:p['headers'].append(['X'])),('extra',lambda p:p.update(extra=True))]:header(name,mut,False)
header('length_zero',lambda p:p['headers'].append(['Content-Length','0']))
header('length_max',lambda p:p['headers'].append(['Content-Length',str(io.CAP)]))
class Fake:
 def __init__(self,data=b'',headers=None,status=200,forbid=False):
  self.data=data;self.offset=0;self.status=status;self.headers=Message();self.reads=0;self.forbid=forbid
  for k,v in headers or [('Content-Type','text/html')]:self.headers[k]=v
 def geturl(self):return io.URL
 def read(self,n):
  self.reads+=1
  if self.forbid:raise AssertionError('HEAD read forbidden')
  b=self.data[self.offset:self.offset+n];self.offset+=len(b);return b
 def __enter__(self):return self
 def __exit__(self,*a):return False
text='DIBCO 2011. Black pixels mark ink. Training data. Testing data.'
html=('<html><p>'+text+'</p><script>HIDDEN</script><a href="guide">Guide</a></html>').encode('utf8')
capture_cases=[]
def fixture(name,head=None,get=None,error=False):
 sub=root+'/'+name;io.local(sub).mkdir();raw=sub+'/entity.bin';methods=[];h=head or Fake(forbid=True);g=get or Fake(html,headers=[('Content-Type','text/html'),('Content-Length',str(len(html)))])
 def opener(method):
  methods.append(method)
  if error:raise OSError('owned fixture only')
  return h if method=='HEAD'else g
 a=capture(opener,sub,raw);assert h.reads==0;assert a['request_methods']==methods
 capture_cases.append(name);return sub,raw,a,g
good,raw,a,g=fixture('capture_good');assert a['success']and a['EOF']and g.reads>0
refuse,rawref,a,g=fixture('capture_refuse',head=Fake(headers=[('Content-Type','application/zip')],forbid=True));assert a['request_methods']==['HEAD']and not a['success']and g.reads==0 and not io.local(rawref).exists()
getref,rawget,a,g=fixture('capture_GET_refuse',get=Fake(headers=[('Content-Type','image/png')],forbid=True));assert a['request_methods']==['HEAD','GET']and not a['success']and g.reads==0 and not io.local(rawget).exists()
_,_,a,_=fixture('capture_error',error=True);assert a['request_methods']==['HEAD']and not a['success']
_,_,a,_=fixture('capture_length_mismatch',get=Fake(html,headers=[('Content-Type','text/html'),('Content-Length',str(len(html)+1))]));assert not a['success']and a['EOF']and a['retained_entity_bytes']==len(html)
_,_,a,_=fixture('capture_overcap',get=Fake(b'x'*(io.CAP+1)));assert not a['success']and a['retained_entity_bytes']<=io.CAP
assert C(html,'utf-8-sig')==D(html,'utf-8-sig');m=C(html,'utf-8-sig');assert m['text_window']==text+' Guide'and'HIDDEN'not in m['text_window'];assert m['anchors'][0]['public_static_URL']=='http://utopia.duth.gr/~ipratika/DIBCO2011/guide'
collection=[]
for name,b,encoding,ready in [('entity',b'<p>A &amp; B</p>','utf-8-sig',True),('latin1','<p>caf\u00e9</p>'.encode('latin1'),'iso8859-1',True),('cp1252',b'<p>\x80</p>','cp1252',True),('ASCII_refusal',b'<p>\xff</p>','ascii',False),('UTF8_refusal',b'\xff','utf-8-sig',False),('cap',b'x'*(io.CAP+1),'utf-8-sig',False),('empty_delimiter',b'<a href="guide?">X</a>','ascii',True),('linkcap',b'<a href="x">x</a>'*513,'ascii',False),('labelcap',b'<a>'+b'x'*257+b'</a>','ascii',False),('window',b'x'*8001,'ascii',True)]:
 values=[]
 for fn in [C,D]:
  try:v=fn(b,encoding)
  except(ValueError,TypeError,UnicodeError,OverflowError,RecursionError):v=None
  assert(v is not None)is ready,name;values.append(v)
 assert values[0]==values[1],name
 if name=='empty_delimiter':assert values[0]['anchors'][0]['public_static_URL']is None
 if name=='window':assert values[0]['window_scalars']==8000 and values[0]['unread_remainder_scalars']==1
 collection.append(name)
def claim(field,literal,scope='SELECTED_2011_RELEASE',abstraction='UNKNOWN'):
 start=text.index(literal);return dict(field=field,scope=scope,literal=literal,start=start,end=start+len(literal),interpretation='Owned synthetic assertion only.',confidence='HIGH',abstraction=abstraction)
empty=dict(claims=[],observations=[],inferences=[],unknowns=[],public_native_example_observed=False)
positive={**empty,'claims':[claim('IDENTITY','DIBCO 2011'),claim('GT_DEFINITION','Black pixels mark ink',abstraction='INK_PIXELS'),claim('ROLE_TRAIN','Training data')]}
negative={**empty,'claims':[claim('IDENTITY','DIBCO 2011'),claim('ROLE_TEST','Testing data')]}
other=copy.deepcopy(positive);other['claims'][1]['scope']='OTHER_NAMED_RESOURCE';other['claims'][2]['scope']='OTHER_NAMED_RESOURCE'
claimcases=[]
for name,c,pred,train in [('positive',positive,True,True),('negative',negative,False,False),('other',other,False,False),('empty',empty,False,False)]:
 aa=CA(c,text);assert aa==CB(c,text)and aa['prediction_pass']is pred and aa['secondary_TRAIN_prediction_pass']is train;claimcases.append(name)
for name,mut in [('badspan',lambda c:c['claims'][0].update(start=1)),('boolspan',lambda c:c['claims'][0].update(start=True)),('duplicate',lambda c:c['claims'].append(c['claims'][0])),('wordcap',lambda c:c['claims'].extend([claim('OTHER',text)]*2)),('oldscope',lambda c:c['claims'][0].update(scope='SELECTED_2019_RELEASE'))]:
 c=copy.deepcopy(positive);mut(c)
 for fn in [CA,CB]:
  try:fn(c,text)
  except(ValueError,TypeError,KeyError):pass
  else:raise AssertionError(name)
 claimcases.append(name)
fresh=[]
badutf,rawbad,a,_=fixture('capture_badUTF8',get=Fake(b'\xff'))
for name,src,rawpath,c,pred,stage in [('positive',good,raw,positive,True,'EXPLICIT_SELECTED_GT_DEFINITION'),('negative',good,raw,negative,False,'NO_QUALIFYING_SELECTED_GT_DEFINITION_IN_WINDOW'),('other',good,raw,other,False,'NO_QUALIFYING_SELECTED_GT_DEFINITION_IN_WINDOW'),('metadata_refusal',refuse,rawref,None,None,'NOT_READY_HEAD_METADATA'),('GET_refusal',getref,rawget,None,None,'NOT_READY_GET_METADATA'),('decode_refusal',badutf,rawbad,None,None,'NOT_READY_HTML_CONTRACT')]:
 out=root+'/'+name+'_extraction';audit=root+'/'+name+'_pre_read.json';stem=root+'/'+name+'_driver'
 t=owned([WORKER,'-I','-S','-B','-X','utf8','tools/E923_driver.py',src,rawpath,out,audit],stem,20);io.write(stem+'_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout'],name
 aa=io.read(audit);assert render(aa).isascii();packet=root+'/'+name+'_final_input.json';io.write(packet,dict(audit=audit,claims=c));dest=root+'/'+name+'_final.json';stem=root+'/'+name+'_final_actor'
 t=owned([WORKER,'-I','-S','-B','-X','utf8','tools/final_E923.py',packet,dest],stem,20);io.write(stem+'_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout'],name
 f=io.read(dest);assert f['P0']=='PASS_SCOPED_PROVENANCE'and f['P1']==stage and f['prediction_pass']is pred and f['all_owned_children_ended'];fresh.append(name)
controls=[]
for name,code,limit in [('failure','raise SystemExit(7)',5),('missing','pass',5),('deadline','import time;time.sleep(5)',.1)]:
 def injected(command,stem,timeout):return owned([WORKER,'-I','-S','-B','-c',code],stem,limit)
 dest=root+'/'+name+'_injected_audit.json';aa=run(good,raw,root+'/'+name+'_injected',dest,synthetic=True,owner=injected);assert aa['stage']=='PARTIAL_EXTRACTION_ACTOR'and aa['all_owned_children_ended']and aa['metadata']is None;assert not io.local(aa['actors'][0]['result']).exists()
 packet=root+'/'+name+'_injected_final_input.json';io.write(packet,dict(audit=dest,claims=None));final=root+'/'+name+'_injected_final.json';stem=root+'/'+name+'_injected_final_actor'
 t=owned([WORKER,'-I','-S','-B','-X','utf8','tools/final_E923.py',packet,final],stem,20);io.write(stem+'_terminal.json',t);assert t['returncode']==0 and io.read(final)['P0']=='PARTIAL_REQUIRED_STAGE';controls.append(name)
t=owned([WORKER,'-I','-S','-B','-c','pass'],root+'/standalone_success',5);io.write(root+'/standalone_success_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout']
strict=[]
for name,b in [('duplicate',b'{"x":1,"x":2}'),('nonfinite',b'{"x":NaN}'),('surrogate',b'{"x":"\\ud800"}'),('badUTF8',b'\xff')]:
 try:decode(b)
 except(ValueError,UnicodeError):strict.append(name)
 else:raise AssertionError(name)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',owned_only=True,network_requests=0,header_cases=cases,capture_cases=capture_cases,collection_cases=collection,claim_cases=claimcases,fresh_full_driver_final_entries=fresh,real_injected_partial_actor_controls=controls,standalone_success=True,strict_JSON_refusals=strict,HEAD_never_read_and_ineligible_GET_never_started_or_read=True,full_final_serialization_strict_reread=True))
print('E923 source-free scientific correctness and full-path qualification PASS.')
