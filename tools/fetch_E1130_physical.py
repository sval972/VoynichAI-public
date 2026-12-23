"""Bounded exact-URL GET with all response bodies retained; no silent retry."""
import sys,time,io,argparse
from pathlib import Path
from urllib.request import Request,build_opener,HTTPRedirectHandler
from datetime import datetime,timezone
from PIL import Image
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1130_physical_io import check,load,write,sha
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):raise ValueError('Redirect outside exact frozen URL refused: '+newurl)
def main():
    a=argparse.ArgumentParser();a.add_argument('attempt',type=int,choices=(1,2));args=a.parse_args();reg=check();base=R/'results/E1130/physical'
    assert not (base/'acquisition.json').exists(),'Acquisition already complete'
    for i in range(1,args.attempt):assert load(f'results/E1130/physical/request_{i}.json')['success'] is False
    marker=f'results/E1130/physical/request_{args.attempt}_started.json';url=load('results/E1130/physical/panel.json')['image']['url']
    write(marker,dict(utc=datetime.now(timezone.utc).isoformat(),attempt=args.attempt,url=url));cache=R/'data/images/E1130';cache.mkdir(parents=True,exist_ok=True)
    row=dict(attempt=args.attempt,url=url,success=False);start=time.monotonic();body=bytearray()
    try:
        with build_opener(NoRedirect()).open(Request(url,headers={'User-Agent':'VoynichAI-local-research/0.1'}),timeout=reg['timeout_seconds']) as response:
            row.update(status=response.status,resolved_url=response.url,headers=dict(response.headers))
            while True:
                chunk=response.read(min(65536,reg['response_byte_cap']+1-len(body)))
                if not chunk:break
                body.extend(chunk)
                if len(body)>reg['response_byte_cap']:raise ValueError('Response byte cap')
                if time.monotonic()-start>reg['timeout_seconds']:raise TimeoutError('Request wall cap')
        assert row['resolved_url']==url and row['status']==200
        with Image.open(io.BytesIO(body)) as im:assert im.size==(2793,3761) and im.format=='JPEG';im.verify()
        row['success']=True
    except Exception as e:row.update(error=type(e).__name__,message=str(e))
    finally:
        if body:
            path=f'data/images/E1130/response_{args.attempt}.jpg'
            with (R/path).open('xb') as f:f.write(body)
            row.update(path=path,sha256=sha(path),bytes=len(body))
        row['seconds']=time.monotonic()-start;write(f'results/E1130/physical/request_{args.attempt}.json',row)
    if row['success']:
        preview='data/images/E1130/f78r_navigation.png'
        with Image.open(R/row['path']) as im:
            im.resize((1000,round(im.height*1000/im.width)),Image.Resampling.LANCZOS).save(R/preview)
        write('results/E1130/physical/acquisition.json',dict(**row,preview=preview,preview_sha256=sha(preview),preview_derivation='width1000 LANCZOS navigation only; not source pixels',dimensions=[2793,3761],remaining_requests=0,unused_attempts_retired=2-args.attempt,attribution='Cipher manuscript (Voynich manuscript), Beinecke MS408, Yale University Library. Local research. No rights reassignment.'))
    print(row['success'],row.get('error'),row.get('bytes'),round(row['seconds'],2),flush=True)
if __name__=='__main__':main()
