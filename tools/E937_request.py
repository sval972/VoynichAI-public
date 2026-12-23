"""One exact verified-TLS request; never interpret catalogue content here."""
from pathlib import Path
import sys,time,hashlib,urllib.request,urllib.error,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E937_io import read,write,sha,local,now,permit,REG,BASE,RAW
from tools.E937_seed import URL,CAP
HEADERS={'User-Agent':'VoynichAI bounded annotation source metadata research','Accept':'text/html','Accept-Encoding':'identity'}
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**kw):return None
def capture(response,dest,result):
    if response.status!=200:raise ValueError('non200')
    if response.geturl()!=URL:raise ValueError('resolved URL')
    if response.headers.get_content_type()!='text/html':raise ValueError('MIME')
    if response.headers.get_content_charset()not in [None,'utf-8','UTF-8']:raise ValueError('declared charset')
    if response.headers.get('Content-Encoding','identity').casefold()not in ['','identity']:raise ValueError('encoding')
    ls=response.headers.get_all('Content-Length',[])
    if len(ls)>1 or (ls and not ls[0].isascii())or(ls and not ls[0].isdigit()):raise ValueError('length header')
    length=int(ls[0])if ls else None
    if length is not None and length>CAP:raise ValueError('declared cap')
    start=time.monotonic();total=0;h=hashlib.sha256()
    with dest.open('xb')as f:
        while True:
            if time.monotonic()-start>15:raise TimeoutError('entity deadline')
            chunk=response.read(65536)
            if not chunk:result['EOF']=True;break
            if total+len(chunk)>CAP:raise ValueError('entity cap')
            f.write(chunk);h.update(chunk);total+=len(chunk)
            result.update(entity_bytes=total,stream_SHA256=h.hexdigest())
    if length is not None and length!=total:raise ValueError('length mismatch')
    result.update(success=True,entity_bytes=total,stream_SHA256=h.hexdigest())
def main():
    permit();assert read(REG)['URL']==URL
    raw=local(RAW);raw.parent.mkdir(parents=True,exist_ok=True);assert not raw.exists()
    result=dict(utc=now(),pid=os.getpid(),parent_pid=os.getppid(),URL=URL,headers_sent=HEADERS,
        request_attempts=0,success=False,EOF=False,entity_path=RAW,error_type=None)
    start=time.monotonic()
    write(BASE+'/run/request_start.json',dict(utc=now(),pid=os.getpid(),parent_pid=os.getppid(),URL=URL,one_owned_request_worker=True))
    try:
        req=urllib.request.Request(URL,headers=HEADERS,method='GET')
        result['request_attempts']=1
        try:response=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect()).open(req,timeout=10)
        except urllib.error.HTTPError as e:response=e
        with response:
            write(BASE+'/run/response_headers.json',dict(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),parsed_not_wire_octets=True))
            result.update(status=response.status,resolved_url=response.geturl())
            capture(response,raw,result)
    except Exception as e:
        result['error_type']=type(e).__name__
        write(BASE+'/run/private_request_error.json',dict(type=type(e).__name__,message=str(e)))
    finally:
        result.update(seconds=time.monotonic()-start,finished_utc=now(),retained_entity_bytes=raw.stat().st_size if raw.exists()else 0,
            retained_entity_SHA256=sha(RAW)if raw.exists()else None)
        write(BASE+'/run/acquisition.json',result)
    print('E937 sole request ended; no body/header/error values displayed.')
if __name__=='__main__':main()
