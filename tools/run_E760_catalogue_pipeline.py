"""ONE guarded entrypoint: supervised GET, independent byte audit, inert parse."""
from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
import sys,json,hashlib,subprocess,runpy,time,os
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
def load(p):return json.loads((root/p).read_text())
def dump(p,r):
    with (root/p).open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
def verify():
    for name in ['E760_preregistration.json','E760_code_freeze.json']:
        for p,h in load('data/metadata/'+name)['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def network_worker():
    verify();raw=root/'data/raw/external_methods/E760';raw.mkdir(parents=True,exist_ok=False)
    dump('results/E760/v1/admission/network_start.json',dict(utc=datetime.now(timezone.utc).isoformat(),pid=os.getpid(),parent_pid=os.getppid(),GETs_planned=1))
    url=load('data/metadata/E760_preregistration.json')['exact_initial_URL'];dest=raw/'catalogue_entity.bin'
    r=dict(utc=datetime.now(timezone.utc).isoformat(),url=url,GETs=1,error=None,body_path=None,qualified=False,byte_cap=2097152)
    try:
        req=Request(url,headers={'User-Agent':'VoynichAI bounded source research','Accept':'text/html','Accept-Encoding':'identity'})
        try:response=build_opener(NoRedirect()).open(req,timeout=45)
        except HTTPError as exc:response=exc
        with response:
            length=response.headers.get('Content-Length')
            r.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),content_type=response.headers.get_content_type(),declared_charset=response.headers.get_content_charset())
            r['stream']=retain_http_entity(response,dest,byte_cap=2097152,expected_length=int(length) if length else None)
        r.update(body_path=dest.relative_to(root).as_posix(),bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
        r['qualified']=(r['status']==200 and r['resolved_url']==url and r['stream']['complete'] and r['content_type'] in ['text/html','application/xhtml+xml'])
    except Exception as exc:
        r['error']=repr(exc);dump('data/raw/external_methods/E760/outer_error.json',exception_graph(exc))
        if dest.exists():r.update(body_path=dest.relative_to(root).as_posix(),bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
    r['finished_utc']=datetime.now(timezone.utc).isoformat();dump('results/E760/v1/admission/entity_receipt.json',r)
def pipeline():
    verify();assert load('results/E760/v1/metadata_fixture_result.json')['success']
    out=root/'results/E760/v1/admission';out.mkdir(exist_ok=False)
    stages=[dict(stage='guarded_pipeline_started',utc=datetime.now(timezone.utc).isoformat(),pid=os.getpid())];start=time.perf_counter()
    try:
        p=subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--network-worker'],cwd=root,capture_output=True,text=True,timeout=120)
        supervised=dict(utc=datetime.now(timezone.utc).isoformat(),returncode=p.returncode,timeout=False,stdout=p.stdout,stderr=p.stderr,seconds=time.perf_counter()-start,network_child_ended=True)
    except subprocess.TimeoutExpired as exc:supervised=dict(utc=datetime.now(timezone.utc).isoformat(),timeout=True,stdout=repr(exc.stdout),stderr=repr(exc.stderr),seconds=time.perf_counter()-start,network_child_ended=True,checkpoint='Network child killed/waited; retained prefix not admitted')
    dump('logs/E760_acquisition_supervisor.json',supervised)
    if supervised['timeout'] or supervised['returncode']!=0:
        dump('results/E760/v1/admission/stage_trace.json',stages);raise SystemExit(2)
    stages.append(dict(stage='network_child_ended',utc=datetime.now(timezone.utc).isoformat()))
    runpy.run_path(str(root/'tools/audit_E760_initial_entity.py'),run_name='__main__')
    audit=load('results/E760/v1/admission/entity_audit.json');stages.append(dict(stage='independent_entity_audit_finished',utc=datetime.now(timezone.utc).isoformat()))
    ready=False;reason='ENTITY_NOT_READY'
    if audit['entity_admitted']:
        from src.corpus.catalogue_metadata import inventory_catalogue
        from src.corpus.inert_html_document import DocumentNotReady
        rec=load('results/E760/v1/admission/entity_receipt.json');body=(root/rec['body_path']).read_bytes()
        stages.append(dict(stage='inert_parse_started',utc=datetime.now(timezone.utc).isoformat()))
        try:
            inv=inventory_catalogue(body,rec['declared_charset']);ready=inv['identity_qualified']
            result=dict(utc=datetime.now(timezone.utc).isoformat(),source=rec['body_path'],source_sha256=rec['sha256'],**inv)
            reason=None if ready else 'CATALOGUE_IDENTITY_NOT_READY'
        except DocumentNotReady as exc:
            result=dict(utc=datetime.now(timezone.utc).isoformat(),source=rec['body_path'],source_sha256=rec['sha256'],decode_ready=False,error=str(exc));reason='STRICT_DECODE_NOT_READY'
        dump('results/E760/v1/admission/inert_inventory.json',result)
        stages.append(dict(stage='inert_parse_finished',utc=datetime.now(timezone.utc).isoformat()))
    dump('results/E760/v1/admission/stage_trace.json',stages)
    dump('results/E760/v1/admission/admission_summary.json',dict(utc=datetime.now(timezone.utc).isoformat(),P1='PASS_CATALOGUE_METADATA_ONLY' if ready else 'NOT_READY',
         reason=reason,ordinary_GETs=1,managed_opens=0,views=0,entity_admitted=audit['entity_admitted'],catalogue_identity_qualified=ready,
         manuscript_or_rule_admitted=False,network_child_ended=True))
    print(json.dumps(dict(P1='PASS_CATALOGUE_METADATA_ONLY' if ready else 'NOT_READY',reason=reason,entity_admitted=audit['entity_admitted'])),flush=True)
if __name__=='__main__':network_worker() if '--network-worker' in sys.argv else pipeline()
