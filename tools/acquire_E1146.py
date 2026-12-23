"""One exact registered URL attempt, raw original or partial always preserved."""
import sys,time,hashlib,urllib.request,urllib.error
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1146_io import reg,load,save,verify,sha,attempt_allowed
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):raise urllib.error.HTTPError(req.full_url,code,'Unfollowedredirect',headers,fp)

def main():
    n=int(sys.argv[1]);x=reg();verify(load('data/metadata/E1146_code_freeze.json'));attempt_allowed(n,(R/'results/E1146/source_received.json').exists(),load('results/E1146/requests/attempt1_result.json') if n==2 else None)
    folder=f'results/E1146/requests/attempt{n}';save(folder+'_started.json',dict(attempt=n,utc=datetime.now(timezone.utc).isoformat(),url=x['url'],cap=x['entity_cap'],timeout=x['request_seconds']));start=time.monotonic();body=bytearray();headers={};success=False;error=None;retry=False
    try:
        opener=urllib.request.build_opener(NoRedirect);req=urllib.request.Request(x['url'],headers={'User-Agent':'VoynichAI local research source preservation'})
        with opener.open(req,timeout=x['request_seconds']) as response:
            assert response.geturl()==x['url'];headers=dict(response.headers.items());declared=response.headers.get('Content-Length');declared=int(declared) if declared else None
            if declared is not None and declared>x['entity_cap']:raise ValueError('Declaredsourcecap')
            while True:
                if time.monotonic()-start>x['request_seconds']:raise TimeoutError('Attempt30secondcap')
                remaining=x['entity_cap']-len(body)
                if remaining==0:raise ValueError('Sourcecap reached without certified EOF')
                chunk=response.read(min(65536,remaining))
                if not chunk:break
                body.extend(chunk)
            assert declared is None or declared==len(body)
        assert time.monotonic()-start<=x['request_seconds'] and body[:2]==b'\xff\xd8';p='data/images/E1146_f103r_1006254_original.jpg';dest=R/p;dest.parent.mkdir(exist_ok=True)
        with dest.open('xb') as f:f.write(body)
        with Image.open(dest) as im:dimensions=list(im.size);assert im.format=='JPEG' and dimensions==x['expected_dimensions']
        h=hashlib.sha256(body).hexdigest();save('results/E1146/source_received.json',dict(url=x['url'],page='f103r',group='f103',split='TRAIN',path=p,sha256=h,bytes=len(body),dimensions=dimensions,headers=headers,attempt=n,utc=datetime.now(timezone.utc).isoformat(),pixels_not_yet_viewed=True));success=True
    except BaseException as e:
        error=dict(type=type(e).__name__,message=str(e))
        retry=not body and isinstance(e,(urllib.error.URLError,TimeoutError,ConnectionError)) and not isinstance(e,urllib.error.HTTPError)
        if body:
            with (R/(folder+'_original_partial.bin')).open('xb') as f:f.write(body)
    save(folder+'_result.json',dict(success=success,retry_eligible=retry,attempt=n,seconds=time.monotonic()-start,bytes_read=len(body),sha256=hashlib.sha256(body).hexdigest(),headers=headers,error=error));print('E1146attempt',n,'success',success,'bytes',len(body),'error',error,flush=True)
    if not success:raise SystemExit(2)
if __name__=='__main__':main()
