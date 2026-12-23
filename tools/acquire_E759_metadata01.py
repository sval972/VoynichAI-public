"""One predeclared optional exact-page metadata GET, not a failed-link retry."""
from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
import json,hashlib,subprocess,sys,time
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
def load(p):return json.loads((root/p).read_text())
def dump(p,r):
    with (root/p).open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
def verify():
    for name in ['E759_preregistration.json','E759_metadata01_code_freeze.json']:
        for p,h in load('data/metadata/'+name)['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def worker():
    verify();target=load('data/metadata/E759_metadata01_request_freeze.json');url=target['exact_url']
    assert url in load(target['source'])['result'] and url!=target['failed_catalogue_url_not_retried']
    (root/'results/E759/v1').mkdir(parents=True,exist_ok=False)
    raw=root/'data/raw/external_methods/E759';raw.mkdir(parents=True,exist_ok=False)
    rec=dict(utc=datetime.now(timezone.utc).isoformat(),url=url,GETs=1,ordinary_metadata_ordinal=1,
             error=None,body_path=None,qualified=False,byte_cap=2097152)
    dest=raw/'metadata01_entity.bin'
    try:
        req=Request(url,headers={'User-Agent':'VoynichAI bounded source research','Accept':'text/html','Accept-Encoding':'identity'})
        try:response=build_opener(NoRedirect()).open(req,timeout=45)
        except HTTPError as exc:response=exc
        with response:
            length=response.headers.get('Content-Length')
            rec.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),
                       content_type=response.headers.get_content_type(),declared_charset=response.headers.get_content_charset())
            rec['stream']=retain_http_entity(response,dest,byte_cap=2097152,expected_length=int(length) if length else None)
        rec.update(body_path=dest.relative_to(root).as_posix(),bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
        rec['qualified']=(rec['status']==200 and rec['resolved_url']==url and rec['stream']['complete'] and rec['content_type'] in ['text/html','application/xhtml+xml'])
    except Exception as exc:
        rec['error']=repr(exc);dump('data/raw/external_methods/E759/metadata01_outer_error.json',exception_graph(exc))
        if dest.exists():rec.update(body_path=dest.relative_to(root).as_posix(),bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
    dump('results/E759/v1/metadata01_receipt.json',rec);print(json.dumps(dict(qualified=rec['qualified'],status=rec.get('status'),bytes=rec.get('bytes'),error=rec['error'])),flush=True)
def main():
    verify();start=time.perf_counter()
    try:
        p=subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--worker'],cwd=root,capture_output=True,text=True,timeout=120)
        r=dict(utc=datetime.now(timezone.utc).isoformat(),returncode=p.returncode,timeout=False,stdout=p.stdout,stderr=p.stderr,seconds=time.perf_counter()-start)
    except subprocess.TimeoutExpired as exc:r=dict(utc=datetime.now(timezone.utc).isoformat(),timeout=True,stdout=repr(exc.stdout),stderr=repr(exc.stderr),seconds=time.perf_counter()-start,checkpoint='Child killed/waited; retained prefix not admitted')
    dump('logs/E759_metadata01_supervisor.json',r);print(json.dumps(r),flush=True)
    if r['timeout'] or r['returncode']!=0:raise SystemExit(2)
if __name__=='__main__':worker() if '--worker' in sys.argv else main()
