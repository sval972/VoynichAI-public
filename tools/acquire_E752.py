"""Exactly one bounded source GET, supervised by a90-second parent."""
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
    for name in ['E752_preregistration.json','E752_code_freeze.json']:
        reg=json.loads((root/'data/metadata'/name).read_text())
        for p,h in reg['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def worker():
    verify()
    out=root/'results/E752/v1';out.mkdir(parents=True,exist_ok=False)
    raw=root/'data/raw/external_methods/E752';raw.mkdir(parents=True,exist_ok=False)
    url='https://www.mgh-bibliothek.de/dokumente/b/b043391.pdf'
    rec=dict(utc=datetime.now(timezone.utc).isoformat(),url=url,GETs=1,
             redirects=False,qualified=False,body_path=None,error=None)
    start=time.perf_counter()
    try:
        request=Request(url,headers={'User-Agent':'VoynichAI bounded source research','Accept':'application/pdf','Accept-Encoding':'identity'})
        try:response=build_opener(NoRedirect()).open(request,timeout=45)
        except HTTPError as e:response=e
        with response:
            rec.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()))
            length=response.headers.get('Content-Length')
            rec['stream']=retain_http_entity(response,raw/'source_entity.bin',byte_cap=8388608,
                                            expected_length=int(length) if length else None)
        p=raw/'source_entity.bin';body=p.read_bytes()
        rec.update(body_path=p.relative_to(root).as_posix(),bytes=len(body),sha256=hashlib.sha256(body).hexdigest())
        rec['qualified']=(rec['status']==200 and rec['resolved_url']==url and rec['stream']['complete']
                          and body.startswith(b'%PDF-') and len(body)<8388608)
    except Exception as e:
        rec['error']=repr(e);dump('data/raw/external_methods/E752/outer_error.json',exception_graph(e))
        p=raw/'source_entity.bin'
        if p.exists():rec.update(body_path=p.relative_to(root).as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    rec['seconds']=time.perf_counter()-start
    dump('results/E752/v1/acquisition_receipt.json',rec)
    print(json.dumps(rec),flush=True)
def main():
    verify();start=time.perf_counter()
    try:
        p=subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--worker'],cwd=root,capture_output=True,text=True,timeout=90)
        rec=dict(utc=datetime.now(timezone.utc).isoformat(),returncode=p.returncode,
                 timeout=False,seconds=time.perf_counter()-start,stdout=p.stdout,stderr=p.stderr)
    except subprocess.TimeoutExpired as e:
        rec=dict(utc=datetime.now(timezone.utc).isoformat(),timeout=True,seconds=time.perf_counter()-start,
                 stdout=repr(e.stdout),stderr=repr(e.stderr),positive_gate=False,
                 checkpoint='Child killed/waited by subprocess.run; retained source prefix is not complete')
    dump('logs/E752_acquisition_supervisor.json',rec)
    print(json.dumps(rec),flush=True)
    if rec['timeout'] or rec['returncode']!=0:raise SystemExit(2)
if __name__=='__main__':worker() if '--worker' in sys.argv else main()
