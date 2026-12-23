"""One asset, optional one frozen-rule redirect. No file-format/body interpretation."""
from pathlib import Path
import sys,os,time,hashlib,urllib.request,urllib.error
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E907_io import read,write,sha,local,now,permit,REG,BASE,RAW
from tools.E907_routes import redirect
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**kw):return None
def capture(response,dest,expected,result,start=None):
 start=time.monotonic()if start is None else start
 size=int(expected['descriptor']['size']);fmt=expected['descriptor']['format']
 allowed=['application/pdf','application/octet-stream']if fmt=='Text PDF'else['application/xml','text/xml','application/octet-stream']
 if type(response.status)is not int or response.status!=200:raise ValueError('status')
 if response.headers.get_content_type()not in allowed:raise ValueError('MIME')
 if response.headers.get('Content-Encoding','identity').casefold()not in ['','identity']:raise ValueError('encoding')
 lengths=response.headers.get_all('Content-Length',[])
 if len(lengths)>1 or lengths and(not lengths[0].isascii()or not lengths[0].isdigit()or int(lengths[0])!=size):raise ValueError('length header')
 hs={k:hashlib.new(k)for k in ['sha256','md5','sha1']};n=0
 with dest.open('xb')as f:
  while True:
   if time.monotonic()-start>100:raise TimeoutError('asset deadline')
   b=response.read(65536)
   if not b:result['EOF']=True;break
   if n+len(b)>size:result['over_cap_observed']=True;raise ValueError('entity cap')
   f.write(b);n+=len(b)
   for h in hs.values():h.update(b)
   result.update(entity_bytes=n,stream_hashes={k:h.hexdigest()for k,h in hs.items()})
 if n!=size:raise ValueError('entity length mismatch')
 result.update(complete=True,entity_bytes=n,stream_hashes={k:h.hexdigest()for k,h in hs.items()})
 result['provider_checksum_match']=all(result['stream_hashes'][k]==expected['descriptor'][k]for k in ['md5','sha1'])
 result['success']=result['provider_checksum_match']
 if not result['success']:raise ValueError('source checksum mismatch')
def main():
 permit();index=int(sys.argv[1]);assert index in [0,1]
 expected=read(REG)['assets'][index];out=BASE+'/run/asset'+str(index)
 raw=RAW+'/'+str(index)+'_entity.bin';local(raw).parent.mkdir(parents=True,exist_ok=True)
 assert not local(raw).exists()
 headers={'User-Agent':'VoynichAI exact derivative asset byte research','Accept-Encoding':'identity',
  'Accept':'application/pdf'if index==0 else'application/xml,text/xml'}
 result=dict(utc=now(),index=index,pid=os.getpid(),parent_pid=os.getppid(),URL=expected['URL'],
  entity_path=raw,attempts_recorded=0,steps=[],success=False,complete=False,EOF=False,
  entity_bytes=0,stream_hashes=None,provider_checksum_match=None,over_cap_observed=False,error_type=None)
 write(out+'/request_start.json',dict(utc=now(),pid=os.getpid(),index=index,URL=expected['URL'],headers_sent=headers))
 start=time.monotonic();url=expected['URL']
 try:
  opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
  for step in range(2):
   if time.monotonic()-start>100:raise TimeoutError('asset deadline')
   result['attempts_recorded']+=1
   try:response=opener.open(urllib.request.Request(url,headers=headers,method='GET'),timeout=15)
   except urllib.error.HTTPError as e:response=e
   with response:
    result['steps'].append(dict(requested_url=url,resolved_url=response.geturl(),status=response.status,
     headers=list(response.headers.items()),parsed_headers_not_wire_octets=True))
    if response.geturl()!=url:raise ValueError('unrecorded redirect')
    if response.status in [301,302,303,307,308]:
     locations=response.headers.get_all('Location',[])
     if step!=0 or len(locations)!=1 or not redirect(locations[0],expected['descriptor']['name']):raise ValueError('redirect gate')
     url=locations[0];continue
    capture(response,local(raw),expected,result,start);break
 except Exception as e:
  result['error_type']=type(e).__name__
  write(out+'/private_error.json',dict(type=type(e).__name__,message=str(e)))
 finally:
  result.update(finished_utc=now(),seconds=time.monotonic()-start,
   retained_bytes=local(raw).stat().st_size if local(raw).exists()else 0,
   retained_SHA256=sha(raw)if local(raw).exists()else None)
  write(out+'/acquisition.json',result)
 print('E907 owned request ended; no body/header/Location/error values displayed.')
if __name__=='__main__':main()
