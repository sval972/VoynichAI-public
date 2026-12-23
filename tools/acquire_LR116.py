"""One exact PDF GET; immutable receipt and supervised timeout checkpoint."""
from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
import hashlib,json,sys,subprocess,time
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
def dump(p,r):
    with (root/p).open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
def verify():
    for name in ['LR116_preregistration.json','LR116_code_freeze.json']:
        for p,h in json.loads((root/'data/metadata'/name).read_text())['bindings'].items():
            assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def worker():
    verify();(root/'results/LR116/v1').mkdir(parents=True,exist_ok=False)
    raw=root/'data/raw/external_methods/LR116';raw.mkdir(parents=True,exist_ok=False)
    url='https://digital.slub-dresden.de/data/kitodo/Brsfded_39946221X-19130421/Brsfded_39946221X-19130421_tif/jpegs/Brsfded_39946221X-19130421.pdf'
    rec=dict(utc=datetime.now(timezone.utc).isoformat(),url=url,GETs=1,redirects=False,
             qualified=False,body_path=None,error=None,byte_cap=33554432)
    try:
        req=Request(url,headers={'User-Agent':'VoynichAI bounded source research','Accept':'application/pdf','Accept-Encoding':'identity'})
        try:response=build_opener(NoRedirect()).open(req,timeout=45)
        except HTTPError as exc:response=exc
        with response:
            rec.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()))
            length=response.headers.get('Content-Length')
            rec['stream']=retain_http_entity(response,raw/'source_entity.bin',byte_cap=33554432,expected_length=int(length) if length else None)
        body=(raw/'source_entity.bin').read_bytes()
        rec.update(body_path='data/raw/external_methods/LR116/source_entity.bin',bytes=len(body),sha256=hashlib.sha256(body).hexdigest())
        rec['qualified']=(rec['status']==200 and rec['resolved_url']==url and rec['stream']['complete'] and body.startswith(b'%PDF-') and b'%%EOF' in body[-2048:])
    except Exception as exc:
        rec['error']=repr(exc);dump('data/raw/external_methods/LR116/outer_error.json',exception_graph(exc))
        path=raw/'source_entity.bin'
        if path.exists():rec.update(body_path=path.relative_to(root).as_posix(),bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    dump('results/LR116/v1/acquisition_receipt.json',rec);print(json.dumps(rec),flush=True)
def main():
    verify();start=time.perf_counter()
    try:
        p=subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--worker'],cwd=root,capture_output=True,text=True,timeout=90)
        r=dict(utc=datetime.now(timezone.utc).isoformat(),returncode=p.returncode,timeout=False,seconds=time.perf_counter()-start,stdout=p.stdout,stderr=p.stderr)
    except subprocess.TimeoutExpired as exc:
        r=dict(utc=datetime.now(timezone.utc).isoformat(),timeout=True,seconds=time.perf_counter()-start,stdout=repr(exc.stdout),stderr=repr(exc.stderr),checkpoint='Child killed/waited; source prefix retained, not qualified')
    dump('logs/LR116_acquisition_supervisor.json',r);print(json.dumps(r),flush=True)
    if r['timeout'] or r['returncode']!=0:raise SystemExit(2)
if __name__=='__main__':worker() if '--worker' in sys.argv else main()
