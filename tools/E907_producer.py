"""Byte-check interpretation A; local streamed hashes and response gates."""
import hashlib,email.message
from pathlib import Path
from tools.E907_routes import redirect
def digest(p):
 if not Path(p).is_file():return None
 hs={k:hashlib.new(k)for k in ['sha256','md5','sha1']};n=0
 with Path(p).open('rb')as f:
  while True:
   b=f.read(65536)
   if not b:break
   n+=len(b)
   for h in hs.values():h.update(b)
 return dict(bytes=n,**{k:h.hexdigest()for k,h in hs.items()})
def inspect(expected,receipt,d,index):
 if receipt is None:return dict(index=index,started=False,raw=d,transport_ready=False,source_match=False,admitted=False)
 if type(receipt)is not dict or type(receipt.get('index'))is not int or receipt['index']!=index or receipt.get('URL')!=expected['URL']:raise ValueError('receipt identity')
 n=d['bytes']if d is not None else 0;h=d['sha256']if d is not None else None
 if type(receipt.get('retained_bytes'))is not int or receipt['retained_bytes']!=n or receipt.get('retained_SHA256')!=h:raise ValueError('retained provenance')
 steps=receipt.get('steps');attempts=receipt.get('attempts_recorded')
 if type(steps)is not list or len(steps)>2 or type(attempts)is not int or not 0<=len(steps)<=attempts<=2:raise ValueError('steps')
 for k in ['success','complete','EOF','over_cap_observed']:
  if type(receipt.get(k))is not bool:raise ValueError('flag')
 route=True;current=expected['URL']
 for j,s in enumerate(steps):
  if type(s)is not dict or type(s.get('status'))is not int or type(s.get('headers'))is not list:raise ValueError('step')
  route=route and s.get('requested_url')==s.get('resolved_url')==current
  msg=email.message.Message()
  for pair in s['headers']:
   if type(pair)is not list or len(pair)!=2 or any(type(v)is not str for v in pair):raise ValueError('header')
   msg[pair[0]]=pair[1]
  if j<len(steps)-1:
   loc=msg.get_all('Location',[])
   good=j==0 and s['status']in [301,302,303,307,308]and len(loc)==1 and redirect(loc[0],expected['descriptor']['name'])
   route=route and good
   current=loc[0]if good else None
 final_ok=False
 if steps:
  s=steps[-1];allowed=['application/pdf','application/octet-stream']if index==0 else['application/xml','text/xml','application/octet-stream']
  lengths=msg.get_all('Content-Length',[])
  length=not lengths or len(lengths)==1 and lengths[0].isascii()and lengths[0].isdigit()and int(lengths[0])==int(expected['descriptor']['size'])
  final_ok=s['status']==200 and msg.get_content_type()in allowed and msg.get('Content-Encoding','identity').casefold()in ['','identity']and length
 size=int(expected['descriptor']['size']);stream=receipt.get('stream_hashes')
 raw_ready=d is not None and d['bytes']==size
 stream_ready=raw_ready and type(stream)is dict and all(stream.get(k)==d[k]for k in ['md5','sha1','sha256'])and receipt.get('retained_SHA256')==d['sha256']and receipt.get('entity_bytes')==receipt.get('retained_bytes')==size
 transport=route and final_ok and attempts==len(steps)and receipt['complete']and receipt['EOF']and not receipt['over_cap_observed']and stream_ready
 match=raw_ready and all(d[k]==expected['descriptor'][k]for k in ['md5','sha1'])
 admitted=transport and match and receipt['success']and receipt.get('provider_checksum_match')is True and receipt.get('error_type')is None
 return dict(index=index,started=True,raw=d,transport_ready=bool(transport),source_match=bool(match),admitted=bool(admitted))
