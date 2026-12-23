from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
import sys,json,hashlib,subprocess,runpy,os,time
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
from src.corpus.museum_literal_digitization_v2 import inspect_metadata
from tools.E768_transport_gate import transport_ready
out=root/'results/E768/v1/admission'
def now():return datetime.now(timezone.utc).isoformat()
def load(p):return json.loads((root/p).read_text())
def write(p,r):
    with p.open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
def verify():
    for name in ['E768_preregistration.json','E768_code_freeze.json']:
        for p,h in load('data/metadata/'+name)['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
def trace(stage,**fields):
    with (out/'stage_trace.jsonl').open('a',encoding='utf-8') as f:
        f.write(json.dumps(dict(utc=now(),stage=stage,**fields))+'\n');f.flush();os.fsync(f.fileno())
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def network():
    verify();raw=root/'data/raw/external_methods/E768';raw.mkdir(parents=True,exist_ok=False)
    url=load('data/metadata/E768_preregistration.json')['exact_metadata_URL']
    write(out/'network_start.json',dict(utc=now(),pid=os.getpid(),parent_pid=os.getppid(),GETs_planned=1))
    dest=raw/'entity.bin';r=dict(utc=now(),url=url,GETs=1,error=None,body_path=None,stream=None)
    try:
        req=Request(url,headers={'User-Agent':'VoynichAI bounded source research','Accept':'text/html','Accept-Encoding':'identity'})
        try:response=build_opener(NoRedirect()).open(req,timeout=45)
        except HTTPError as error:response=error
        with response:
            r.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),
                content_type=response.headers.get_content_type(),content_encoding=response.headers.get('Content-Encoding'),byte_cap=8388608)
            length=response.headers.get('Content-Length')
            r['stream']=retain_http_entity(response,dest,byte_cap=8388608,expected_length=int(length) if length else None)
    except Exception as error:
        r['error']=repr(error);write(raw/'outer_error.json',exception_graph(error))
    if dest.exists():r.update(body_path=dest.relative_to(root).as_posix(),bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
    r['finished_utc']=now();write(out/'entity_receipt.json',r)
def main():
    verify();assert load('results/E768/v1/policy_qualification_v2.json')['status']=='PASS'
    assert load('results/E768/v1/transport_qualification.json')['status']=='PASS'
    out.mkdir(exist_ok=False);(out/'stage_trace.jsonl').touch(exist_ok=False);trace('guarded_parent_started',pid=os.getpid())
    started=time.perf_counter()
    try:
        p=subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--network'],cwd=root,capture_output=True,text=True,timeout=90)
        sup=dict(utc=now(),returncode=p.returncode,timeout=False,stdout=p.stdout,stderr=p.stderr,child_ended=True,seconds=time.perf_counter()-started)
    except subprocess.TimeoutExpired as error:
        sup=dict(utc=now(),timeout=True,stdout=repr(error.stdout),stderr=repr(error.stderr),child_ended=True,
            seconds=time.perf_counter()-started,checkpoint='Owned child killed/waited; retained prefix NOT_READY, no retry')
    write(root/'logs/E768_network_supervisor.json',sup);trace('network_child_ended')
    transport=identity=pointer=False;reason='NETWORK_NOT_READY'
    if not sup['timeout'] and sup['returncode']==0:
        runpy.run_path(str(root/'tools/audit_E768_entity.py'),run_name='__main__');trace('independent_entity_audit_finished')
        r=load('results/E768/v1/admission/entity_receipt.json');transport=load('results/E768/v1/admission/entity_audit.json')['HTML_transport_ready']
        assert transport==transport_ready(r)
        reason='TRANSPORT_NOT_READY'
        if transport:
            trace('strict_UTF8_static_parse_started')
            m=inspect_metadata((root/r['body_path']).read_bytes(),r['url']);m['utc']=now();m['source_sha256']=r['sha256']
            write(out/'metadata_inventory.json',m);identity=m['identity_ready'];pointer=m['pointer_ready']
            reason=None if pointer else 'IDENTITY_OR_FIRST_POINTER_NOT_READY';trace('static_parse_finished')
    summary=dict(utc=now(),transport_ready=transport,P1='PASS_COMPLETE_IDENTITY_METADATA_ONLY' if transport and identity else 'NOT_READY',
        P2='PASS_SOURCE_PROVIDED_DIGITIZATION_POINTER_ONLY' if pointer else 'NOT_READY',reason=reason,
        ordinary_GET_attempts=1,target_pointer_requests=0,views=0,managed_actions=0,all_launched_children_ended=True,
        target_kind_bytes_dimensions_coverage_unknown=True,no_native_or_protected_body=True)
    write(out/'summary.json',summary);trace('pipeline_finished');print(json.dumps(summary))
if __name__=='__main__':network() if '--network' in sys.argv else main()
