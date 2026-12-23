"""One no-follow GET; private entity bytes, no error prose or fallback."""
import hashlib,re,time,urllib.request,urllib.error,http.client
from email.message import Message

class NoFollow(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):return None

def headers_ok(pairs,spec):
 d={}
 for k,v in pairs:d.setdefault(k.lower(),[]).append(v)
 for k in ['content-type','content-length','content-encoding']:
  if len(d.get(k,[]))>1:return False,None
 if 'content-type'not in d:return False,None
 m=Message();m['content-type']=d['content-type'][0];params=m.get_params()
 if not params or params[0][0].lower()not in spec['accepted_MIME']:return False,None
 charsets=[v for k,v in params[1:]if k.lower()=='charset']
 if len(charsets)>1 or any(not isinstance(x,str)or x.lower()not in ['utf8','utf-8']for x in charsets):return False,None
 if 'content-encoding'in d and d['content-encoding'][0].strip().lower()!='identity':return False,None
 length=None
 if 'content-length'in d:
  v=d['content-length'][0].strip()
  if re.fullmatch('[0-9]{1,20}',v)is None:return False,None
  length=int(v)
  if length>spec['body_cap']:return False,None
 return True,length

def acquire(spec,opener=None,clock=time.monotonic):
 opener=opener or urllib.request.build_opener(NoFollow())
 req=urllib.request.Request(spec['url'],headers={'Accept':spec['Accept'],'Accept-Encoding':spec['Accept_Encoding'],'User-Agent':spec['User_Agent']},method='GET')
 meta=dict(logical_open_calls=1,explicit_read_calls=0,observed_body_bytes=0,status=None,header_pairs=[],requested_url=spec['url'],reported_url=None,body_status='NOT_READ',EOF=False,private_error_class=None,wire_and_backend_operations='NOT_TRACED')
 body=None;response=None
 try:
  try:response=opener.open(req,timeout=spec['socket_seconds'])
  except urllib.error.HTTPError as e:response=e
  meta['status']=response.code;meta['header_pairs']=list(response.headers.items());meta['reported_url']=response.geturl()
  ok,length=headers_ok(meta['header_pairs'],spec)
  if meta['status']!=200 or not ok or meta['reported_url']!=spec['url']:
   meta['body_status']='HEADER_OR_STATUS_REFUSAL';return meta,None
  start=clock();body=bytearray();meta['body_status']='PARTIAL'
  while True:
   if clock()-start>=spec['total_body_budget_seconds']:
    meta['body_status']='DEADLINE';break
   # One byte can be retained beyond the complete-entity cap solely to detect overflow.
   amount=min(8192,spec['body_cap']+1-len(body));assert amount>0
   meta['explicit_read_calls']+=1
   try:chunk=response.read(amount)
   except http.client.IncompleteRead as e:
    if type(e.partial)is bytes and len(e.partial)<=amount:body.extend(e.partial)
    raise
   if not isinstance(chunk,bytes)or len(chunk)>amount:raise ValueError('invalid reader')
   if not chunk:
    meta['EOF']=True;meta['body_status']='COMPLETE'if length is None or length==len(body)else'LENGTH_MISMATCH';break
   body.extend(chunk)
   if len(body)>spec['body_cap']:
    meta['body_status']='OVER_CAP';break
 except Exception as e:
  meta['private_error_class']=type(e).__name__;meta['body_status']='BODY_ERROR'if body is not None else'TRANSPORT_ERROR'
 finally:
  if response is not None:response.close()
 if body is not None:
  body=bytes(body);meta['observed_body_bytes']=len(body);meta['body_SHA256']=hashlib.sha256(body).hexdigest()
 return meta,body
