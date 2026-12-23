from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
import json,sys,hashlib,os,time,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E781_contract import metadata_url,http_gate
from tools.E788_contract import catalogue,metadata
from tools.E788_contract import query_url,choose
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
OUT='results/E788/v1/run';RAW='data/raw/external_methods/E788'
def now():return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def write(relative,value):
    p=(R/relative).resolve()
    if not p.is_relative_to(R):raise ValueError('outside project')
    with p.open('x',encoding='utf8') as f:json.dump(value,f,indent=2,ensure_ascii=False);f.write('\n')
def verify():
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/E788_{name}.json')['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*a,**k):return None
def worker(i):
    verify();plan=read(f'{OUT}/{i:02d}_plan.json');assert type(i) is int and 0<=i<6 and i==plan['index']
    assert plan['url']==(query_url(i) if i<3 else metadata_url(plan['identifier']))
    write(f'{OUT}/{i:02d}_network_start.json',dict(utc=now(),pid=os.getpid(),parent_pid=os.getppid(),plan=plan))
    dest=R/RAW/f'{i:02d}_entity.bin';r=dict(utc=now(),url=plan['url'],index=i,kind=plan['kind'],identifier=plan.get('identifier'),GET_attempts=1,error=None,stream=None,body_path=None,headers_sent={'User-Agent':'VoynichAI bounded historical metadata research','Accept':'application/json','Accept-Encoding':'identity'})
    try:
        req=Request(r['url'],headers=r['headers_sent'])
        try:response=build_opener(NoRedirect()).open(req,timeout=45)
        except HTTPError as error:response=error
        with response:
            r.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),content_type=response.headers.get_content_type(),content_encoding=response.headers.get('Content-Encoding','identity'))
            length=response.headers.get('Content-Length');r['stream']=retain_http_entity(response,dest,byte_cap=4194304,expected_length=int(length) if length is not None else None)
    except Exception as error:r['error']=repr(error);write(f'{RAW}/{i:02d}_outer_error.json',exception_graph(error))
    if dest.exists():r.update(body_path=dest.relative_to(R).as_posix(),bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
    r['finished_utc']=now();write(f'{OUT}/{i:02d}_receipt.json',r)
def main():
    verify();(R/OUT).mkdir(exist_ok=False);(R/RAW).mkdir(parents=True,exist_ok=False);start=time.monotonic()
    plans=[dict(index=i,kind='catalogue',url=query_url(i)) for i in range(3)];slots=[dict(admitted=False,reason='NOT_EXECUTED') for _ in range(3)];completed=[];stop=None;i=0
    write(f'{OUT}/start.json',dict(utc=now(),parent_pid=os.getpid(),max_GETs=6,deadline_seconds=480))
    while i<len(plans):
        if time.monotonic()-start>=480:stop='TOTAL_DEADLINE';break
        plan=plans[i];write(f'{OUT}/{i:02d}_plan.json',plan)
        try:
            p=subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--request',str(i)],cwd=R,capture_output=True,text=True,timeout=min(120,480-(time.monotonic()-start)))
            s=dict(utc=now(),returncode=p.returncode,timeout=False,stdout=p.stdout,stderr=p.stderr,child_ended=True,parent_pid=os.getpid())
        except subprocess.TimeoutExpired as e:s=dict(utc=now(),timeout=True,stdout=repr(e.stdout),stderr=repr(e.stderr),child_ended=True,parent_pid=os.getpid())
        write(f'{OUT}/{i:02d}_supervisor.json',s)
        if s['timeout'] or s['returncode']!=0:stop='CHILD_FAILED_OR_TIMEOUT';break
        r=read(f'{OUT}/{i:02d}_receipt.json');body=(R/r['body_path']).read_bytes() if r['body_path'] else b''
        a=(catalogue(body) if i<3 else metadata(body,plan['identifier'])) if http_gate(r) else dict(admitted=False,reason='HTTP_OR_TRANSFER_NOT_READY')
        write(f'{OUT}/{i:02d}_analysis.json',a);completed.append(dict(index=i,admitted=a['admitted'],reason=a['reason']))
        if i<3:slots[i]=a
        if r.get('status') in [401,403,429] or r.get('content_type') in ['text/html','application/xhtml+xml'] or body.lstrip().lower().startswith((b'<!doctype html',b'<html')):stop='SHARED_ACCESS_OR_NONJSON_HTML_STOP';break
        if i==2:
            selection=choose(slots);selection['utc']=now();write(f'{OUT}/selection.json',selection)
            for j,identity in enumerate(selection['selected'],3):plans.append(dict(index=j,kind='metadata',identifier=identity,url=metadata_url(identity)))
        i+=1
    write(f'{OUT}/summary.json',dict(utc=now(),planned=plans,completed=completed,stop_reason=stop,all_children_ended=True,seconds=time.monotonic()-start,PDF_downloads=0,image_views=0,native_or_protected_body=False))
    print(json.dumps(read(f'{OUT}/summary.json')))
if __name__=='__main__':worker(int(sys.argv[2])) if len(sys.argv)>1 and sys.argv[1]=='--request' else main()
