from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
import json,sys,os,hashlib,time,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
from tools.E780_form_inventory_v2 import analyze
OUT=R/'results/E780/v1/form_source_v2'
def now():return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads((R/p).read_text())
def write(p,v):
    with (R/p).open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
def verify():
    for name in ['E780_preregistration.json','E780_phaseA_amendment_v2.json','E780_form_code_freeze_v2.json']:
        for p,h in read('data/metadata/'+name)['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*a,**k):return None
def network():
    verify();raw=R/'literature/raw/E780/phaseA';raw.mkdir(parents=True,exist_ok=False)
    write('results/E780/v1/form_source_v2/network_start.json',dict(utc=now(),pid=os.getpid(),parent_pid=os.getppid(),planned_GETs=1,actual_API_queries=0))
    dest=raw/'entity.bin';r=dict(utc=now(),url='https://archive.org/advancedsearch.php',GET_attempts=1,actual_API_queries=0,error=None,stream=None,body_path=None,headers_sent={'User-Agent':'VoynichAI bounded source research','Accept':'text/html','Accept-Encoding':'identity'})
    try:
        request=Request(r['url'],headers=r['headers_sent'])
        try:response=build_opener(NoRedirect()).open(request,timeout=45)
        except HTTPError as error:response=error
        with response:
            r.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),content_type=response.headers.get_content_type(),content_encoding=response.headers.get('Content-Encoding','identity'),charset=response.headers.get_content_charset())
            n=response.headers.get('Content-Length');r['stream']=retain_http_entity(response,dest,byte_cap=4194304,expected_length=int(n) if n else None)
    except Exception as error:r['error']=repr(error);write('literature/raw/E780/phaseA/outer_error.json',exception_graph(error))
    if dest.exists():r.update(body_path=dest.relative_to(R).as_posix(),bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
    r['finished_utc']=now();write('results/E780/v1/form_source_v2/entity_receipt.json',r)
def main():
    verify();OUT.mkdir(exist_ok=False);start=time.perf_counter()
    try:
        p=subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--network'],cwd=R,capture_output=True,text=True,timeout=120)
        s=dict(utc=now(),returncode=p.returncode,timeout=False,stdout=p.stdout,stderr=p.stderr,child_ended=True,seconds=time.perf_counter()-start,parent_pid=os.getpid())
    except subprocess.TimeoutExpired as error:s=dict(utc=now(),timeout=True,stdout=repr(error.stdout),stderr=repr(error.stderr),child_ended=True,seconds=time.perf_counter()-start,parent_pid=os.getpid())
    write('logs/E780_form_network_supervisor_v2.json',s);ready=False
    if not s['timeout'] and s['returncode']==0:
        r=read('results/E780/v1/form_source_v2/entity_receipt.json');v=r.get('stream') or {}
        complete=r.get('status')==200 and r.get('resolved_url')==r['url'] and r.get('content_type')=='text/html' and r.get('content_encoding','identity').lower() in ['','identity'] and r['error'] is None and v.get('complete') and v.get('eof_seen') and v.get('termination')=='eof' and v.get('exception') is None and v.get('declared_length_matches') is not False
        if complete:
            body=(R/r['body_path']).read_bytes();inventory=analyze(body);inventory.update(utc=now(),source=r['body_path'],source_sha256=r['sha256'],inert_only=True,scripts_assets_links_executed=0)
            write('results/E780/v1/form_source_v2/inventory.json',inventory);ready=bool(inventory['ready_form_indices'])
    summary=dict(utc=now(),phaseA_form_ready=ready,preparation_GET_attempts=1,actual_API_queries=0,all_children_ended=True,scripts_assets_links_executed=0,phaseB_executed=False)
    write('results/E780/v1/form_source_v2/summary.json',summary);print(json.dumps(summary))
if __name__=='__main__':network() if '--network' in sys.argv else main()
