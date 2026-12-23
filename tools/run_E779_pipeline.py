"""One exact verified public HTML GET, owned child, retained errors, no source execution."""
from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
import os,sys,json,hashlib,time,subprocess,runpy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
OUT=R/'results/E779/v1/admission'
def now():return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads((R/p).read_text())
def write(p,v):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
def verify():
    for n in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/E779_{n}.json')['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
def trace(stage,**fields):
    with (OUT/'stages.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(dict(utc=now(),stage=stage,**fields))+'\n');f.flush();os.fsync(f.fileno())
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*a,**k):return None
def network():
    verify();reg=read('data/metadata/E779_preregistration.json');raw=R/'data/raw/external_methods/E779';raw.mkdir(parents=True,exist_ok=False)
    write('results/E779/v1/admission/network_start.json',dict(utc=now(),pid=os.getpid(),parent_pid=os.getppid(),planned_GETs=1,default_verified_TLS=True))
    r=dict(utc=now(),url=reg['exact_HTML_URL'],GETs=1,error=None,body_path=None,stream=None,request_headers={'User-Agent':'VoynichAI bounded source research','Accept':'text/html','Accept-Encoding':'identity'},redirects_followed=0)
    dest=raw/'entity.bin'
    try:
        request=Request(r['url'],headers=r['request_headers'])
        try:response=build_opener(NoRedirect()).open(request,timeout=45)
        except HTTPError as error:response=error
        with response:
            r.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),content_type=response.headers.get_content_type(),content_encoding=response.headers.get('Content-Encoding','identity'),charset=response.headers.get_content_charset())
            length=response.headers.get('Content-Length');r['stream']=retain_http_entity(response,dest,byte_cap=8388608,expected_length=int(length) if length else None)
    except Exception as error:r['error']=repr(error);write('data/raw/external_methods/E779/outer_error.json',exception_graph(error))
    if dest.exists():r.update(body_path=dest.relative_to(R).as_posix(),bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
    r['finished_utc']=now();write('results/E779/v1/admission/entity_receipt.json',r)
def main():
    verify();assert read('results/E779/v1/qualification.json')['status']=='PASS';OUT.mkdir(exist_ok=False);trace('parent_started',pid=os.getpid())
    start=time.perf_counter()
    try:
        p=subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--network'],cwd=R,capture_output=True,text=True,timeout=120)
        s=dict(utc=now(),returncode=p.returncode,timeout=False,stdout=p.stdout,stderr=p.stderr,child_ended=True,seconds=time.perf_counter()-start)
    except subprocess.TimeoutExpired as error:s=dict(utc=now(),timeout=True,stdout=repr(error.stdout),stderr=repr(error.stderr),child_ended=True,seconds=time.perf_counter()-start,checkpoint='Child killed/waited; prefix not admitted')
    write('logs/E779_network_supervisor.json',s);trace('network_ended');ready=False;pointers=0
    if not s['timeout'] and s['returncode']==0:
        runpy.run_path(str(R/'tools/audit_E779_entity.py'),run_name='__main__');trace('entity_audited');ready=read('results/E779/v1/admission/entity_audit.json')['HTML_entity_ready']
        if ready:
            runpy.run_path(str(R/'tools/inspect_E779_metadata.py'),run_name='__main__');trace('literal_metadata_inspected');pointers=len(read('results/E779/v1/admission/metadata_inventory.json')['pointers'])
    summary=dict(utc=now(),P1='PASS_COMPLETE_HTML_ENTITY_ONLY' if ready else 'NOT_READY',P2='PASS_SOURCE_BOUND_LITERAL_POINTER_ONLY' if pointers else 'NOT_READY',pointer_count=pointers,ordinary_GET_attempts=1,redirects_retries=0,PDF_downloads=0,managed_actions=0,image_views=0,scripts_links_executed=False,all_children_ended=True,no_rule_argument_evaluation=True,no_native_or_protected_body=True)
    write('results/E779/v1/admission/summary.json',summary);trace('pipeline_finished');print(json.dumps(summary))
if __name__=='__main__':network() if '--network' in sys.argv else main()
