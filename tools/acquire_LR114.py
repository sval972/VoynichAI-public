"""Fixed three-document admission, with no source execution or redirection."""
from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
import sys,json,hashlib,subprocess,time
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
def dump(p,obj):
    with (root/p).open('x',encoding='utf-8') as f:json.dump(obj,f,indent=2);f.write('\n')
def verify():
    for name in ['LR114_preregistration.json','LR114_code_freeze.json']:
        for p,h in json.loads((root/'data/metadata'/name).read_text())['bindings'].items():
            assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def worker():
    verify();(root/'results/LR114/v1').mkdir(parents=True,exist_ok=False)
    raw=root/'data/raw/external_methods/LR114';raw.mkdir(parents=True,exist_ok=False)
    urls=json.loads((root/'data/metadata/LR114_preregistration.json').read_text())['urls'];records=[]
    for index,url in enumerate(urls,1):
        rec=dict(utc=datetime.now(timezone.utc).isoformat(),url=url,GETs=1,error=None,body_path=None,qualified=False)
        destination=raw/f'{index:02d}_entity.bin'
        try:
            request=Request(url,headers={'User-Agent':'VoynichAI bounded source research','Accept':'text/html,text/plain','Accept-Encoding':'identity'})
            try:response=build_opener(NoRedirect()).open(request,timeout=45)
            except HTTPError as e:response=e
            with response:
                length=response.headers.get('Content-Length')
                rec.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),
                           content_type=response.headers.get_content_type(),declared_charset=response.headers.get_content_charset())
                rec['stream']=retain_http_entity(response,destination,byte_cap=131072,expected_length=int(length) if length else None)
            rec.update(body_path=destination.relative_to(root).as_posix(),bytes=destination.stat().st_size,
                       sha256=hashlib.sha256(destination.read_bytes()).hexdigest())
            rec['qualified']=rec['status']==200 and rec['resolved_url']==url and rec['stream']['complete'] and rec['content_type'] in ['text/html','text/plain']
        except Exception as e:
            rec['error']=repr(e);dump(f'data/raw/external_methods/LR114/{index:02d}_outer_error.json',exception_graph(e))
            if destination.exists():rec.update(body_path=destination.relative_to(root).as_posix(),bytes=destination.stat().st_size,sha256=hashlib.sha256(destination.read_bytes()).hexdigest())
        records.append(rec);dump(f'results/LR114/v1/{index:02d}_receipt.json',rec)
        if not rec['qualified']:break
    dump('results/LR114/v1/acquisition_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),
         GETs=len(records),all_complete=len(records)==3 and all(r['qualified'] for r in records),
         records=records,before_static_read=True,no_linked_source_or_image=True))
    print(json.dumps(dict(GETs=len(records),statuses=[r.get('status') for r in records])),flush=True)
def main():
    verify();start=time.perf_counter()
    try:
        p=subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--worker'],cwd=root,capture_output=True,text=True,timeout=120)
        r=dict(utc=datetime.now(timezone.utc).isoformat(),timeout=False,returncode=p.returncode,stdout=p.stdout,stderr=p.stderr,seconds=time.perf_counter()-start)
    except subprocess.TimeoutExpired as e:
        r=dict(utc=datetime.now(timezone.utc).isoformat(),timeout=True,stdout=repr(e.stdout),stderr=repr(e.stderr),seconds=time.perf_counter()-start,positive_gate=False)
    dump('logs/LR114_acquisition_supervisor.json',r);print(json.dumps(r),flush=True)
    if r['timeout'] or r['returncode']!=0:raise SystemExit(2)
if __name__=='__main__':worker() if '--worker' in sys.argv else main()
