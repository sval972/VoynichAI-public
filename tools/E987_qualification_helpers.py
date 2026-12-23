from pathlib import Path
import hashlib,json,base64,urllib.error,http.client
from email.message import Message
from tools import E987_io as io
from tools.E987_request import acquire
API='https://api.github.com/repos/chirila/Voynich-public/git/blobs/'
def blob(payload):
 h=hashlib.sha1(b'blob '+str(len(payload)).encode()+b'\0'+payload).hexdigest()
 return dict(sha=h,node_id='owned_fixture',size=len(payload),url=API+h,content=base64.b64encode(payload).decode(),encoding='base64')
class Headers:
 def __init__(self,pairs,raw=None):self.pairs=pairs;self.raw=raw
 def raw_items(self):return iter(self.pairs)
 def as_bytes(self):return self.raw if self.raw is not None else ''.join(k+': '+v+'\n'for k,v in self.pairs).encode('utf8')
class Response:
 def __init__(self,url,body,status=200,headers=None,partial=False,close_error=False,raw_header=None):
  self.url=url;self.body=body;self.status=status;self.headers=Headers(headers if headers is not None else [['Content-Type','application/json'],['Content-Length',str(len(body))]],raw_header);self.partial=partial;self.close_error=close_error;self.read_calls=0;self.closed=False
 def getcode(self):return self.status
 def geturl(self):return self.url
 def read(self,n):
  self.read_calls+=1
  if self.partial:raise http.client.IncompleteRead(self.body[:5],10)
  return self.body[:n]
 def close(self):
  self.closed=True
  if self.close_error:raise OSError('owned close failure')
class Opener:
 def __init__(self,response=None,error=False):self.response=response;self.error=error;self.calls=0
 def open(self,request,timeout):
  self.calls+=1;assert request.get_method()=='GET'and timeout==10
  if self.error:raise urllib.error.URLError('owned synthetic transport failure')
  return self.response
def packet(folder,payload=b'owned\r\ntext\n',body=None,status=200,headers=None,transport=False,partial=False,close_error=False,raw_header=None,response_url=None):
 obj=blob(payload);pin=dict(blob_SHA1=obj['sha'],bytes=len(payload));raw=json.dumps(obj,separators=(',',':')).encode()if body is None else body
 io.local(folder).mkdir(parents=True,exist_ok=False)
 response=Response(response_url or obj['url'],raw,status,headers,partial,close_error,raw_header);op=Opener(response,transport)
 p=acquire(folder,obj['url'],op);assert op.calls==1
 assert response.closed or transport
 return pin,p,response
def inputs(folder,kind='positive'):
 root=folder+'/private';io.local(root).mkdir(parents=True,exist_ok=False);rows=[]
 for index in range(2):
  payload=b'owned\r\ntext\n'if kind!='negative'else b'owned\x00'
  pin,_,_=packet(root+'/'+str(index),payload,transport=kind=='refusal')
  rows.append(dict(role=['diplomatic_candidate','normalized_candidate'][index],repository_path='Owned/'+str(index),**pin,url=API+pin['blob_SHA1']))
 spec=dict(version='E987_TWO_PINNED_CANDIDATES_V1',sources=rows,entity_cap=True if kind=='nonpass'else 131072,private_root=root,no_native_or_physical_role_admission=True)
 source=folder+'/source.json';out=folder+'/run';dest=folder+'/final.json';config=folder+'/config.json';io.write(source,spec);io.write(config,dict(version='E987_IMMUTABLE_OUTER_V1',source=source,out=out,dest=dest));return config,source,out,dest
def fresh(config,stem,good=True,fault=''):
 cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/final_E987.py','--owned',config]+([fault]if fault else[])
 t=io.owned(cmd,stem,25);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and(t['returncode']==0)==good;return t
