from pathlib import Path
import sys,urllib.error,http.client
from email.message import Message
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1003_io as io
from tools.E1003_request import acquire_one,NoRedirect
from tools.E1003_source_controller import run
from tools.E977_headers_A import decide as A
from tools.E977_headers_B import decide as B
root=io.BASE+'/qualification/transport_v3';io.local(root).mkdir(parents=True,exist_ok=False);spec=io.read(io.SOURCE)
class Response:
 def __init__(self,body=b'{}',status=200,pairs=None,url=None,read_error=None,close_error=False):
  self.body=body;self.status=status;self.url=url;self.read_error=read_error;self.close_error=close_error;self.headers=Message();self.reads=0
  for k,v in(pairs if pairs is not None else[['Content-Type','application/json; charset=utf-8'],['Content-Length',str(len(body))]]):self.headers[k]=v
 def getcode(self):return self.status
 def geturl(self):return self.url
 def read(self,n):
  self.reads+=1
  if self.read_error:raise self.read_error
  return self.body[:n]
 def close(self):
  if self.close_error:raise OSError('owned close fault')
class Opener:
 def __init__(self,response=None,error=None):self.response=response;self.error=error;self.calls=[]
 def open(self,request,timeout):
  self.calls.append((request.full_url,request.get_method(),timeout));assert timeout==10 and request.get_method()=='GET'
  if self.error:raise self.error
  return self.response
cases=[]
def one(name,response=None,error=None,expected='COMPLETE_ENTITY',slot=0):
 if response is not None and response.url is None:response.url=spec['urls'][slot]
 opener=Opener(response,error);p=acquire_one(slot,root+'/'+name,opener);assert p['source_status']==expected,(name,p['source_status']);assert len(opener.calls)==1 and opener.calls[0][0]==spec['urls'][slot];assert (p['header_decision']==A(None,[]) if p['source_status']=='HEADER_REPRESENTATION_OVER_CAP' else A(p['response_status'],p['header_pairs'])==B(p['response_status'],p['header_pairs'])==p['header_decision']);cases.append(name);return p
one('complete repository',Response());one('complete ref',Response(),slot=1);one('transport error',error=urllib.error.URLError('owned private'),expected='TRANSPORT_ERROR')
one('wrong URL',Response(url='https://owned.invalid/'),expected='REPORTED_URL_MISMATCH')
one('status404',Response(status=404),expected='NOT_READY_STATUS')
one('redirect no follow',Response(status=301),expected='NOT_READY_STATUS');assert NoRedirect().redirect_request(None,None,301,'owned',None,'https://owned.invalid')is None
one('header MIME',Response(pairs=[['Content-Type','text/html']]),expected='NOT_READY_MIME')
one('header duplicate',Response(pairs=[['Content-Type','application/json'],['Content-Type','application/json']]),expected='NOT_READY_HEADER_DUPLICATE')
one('encoding refusal',Response(pairs=[['Content-Type','application/json'],['Content-Encoding','gzip']]),expected='NOT_READY_ENCODING')
one('length mismatch',Response(pairs=[['Content-Type','application/json'],['Content-Length','10']]),expected='PARTIAL_ENTITY_LENGTH_MISMATCH')
one('overcap',Response(body=b'x'*(2**20+1),pairs=[['Content-Type','application/json']]),expected='PARTIAL_ENTITY_OVER_CAP')
one('incomplete',Response(read_error=http.client.IncompleteRead(b'owned partial',20)),expected='READ_ERROR')
p=one('close error',Response(close_error=True));assert p['close_error_type']=='OSError'and p['complete_entity_bytes']==2
p=one('oversized header retained',Response(pairs=[['Content-Type','application/json'],['X-Owned','x'*(2**20+1)]]),expected='HEADER_REPRESENTATION_OVER_CAP');assert io.local(root+'/oversized header retained/headers.bin').stat().st_size>2**20 and p['complete_entity_SHA256']is None
for name,script,seconds,rc,timeout in [('source success','pass',2,0,False),('source failure','raise SystemExit(3)',2,3,False),('source deadline','import time;time.sleep(5)',.2,None,True)]:
 t=run(root+'/'+name,True,script,seconds);assert t['child_ended']and t['timeout']is timeout and(rc is None or t['returncode']==rc);cases.append(name)
io.write(io.BASE+'/transport_qualification_v3.json',dict(utc=io.now(),status='PASS',cases=cases,all_owned_children_ended=True,no_external_requests=True,source_status_neq_empty_response=True,bindings={p:io.sha(p)for p in ['tools/E1003_request.py','tools/E1003_source_controller.py','tools/E1003_io.py','tools/E977_headers_A.py','tools/E977_headers_B.py','tools/qualify_E1003_transport_v3_OP.py']}));print('E1003 owned exact-slot HTTP/headers/partial/no-follow/source-process controls PASS.')
