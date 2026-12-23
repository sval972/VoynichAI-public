from pathlib import Path
from urllib.request import Request,build_opener,ProxyHandler
from urllib.error import HTTPError
import sys,json,hashlib,os,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_E789 import write,read,now,supervise,NoRedirect
from tools.E790_contract import source_token,request_url,analyze,stop_gate,CAP,TITLES
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
OUT='results/E790/v1/run';RAW='data/raw/external_methods/E790'
def parent_source():return json.loads((R/'data/raw/external_methods/E789/00_entity.bin').read_bytes())
def verify():
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/E790_{name}.json')['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
def worker(i):
    verify();selection=source_token(parent_source());assert selection['ready'] and selection['row_index']==9 and selection['token']=='plutei'
    plan=read(f'{OUT}/{i:02d}_plan.json');assert type(i) is int and i in (0,1,2) and plan['index']==i and plan['url']==request_url(i,selection['token'])
    if i:assert read(OUT+'/00_analysis.json')['title_field_ready'] is True
    write(f'{OUT}/{i:02d}_network_start.json',dict(utc=now(),pid=os.getpid(),parent_pid=os.getppid(),plan=plan))
    dest=R/RAW/f'{i:02d}_entity.bin';r=dict(utc=now(),url=plan['url'],index=i,method='GET',GET_attempts=1,error=None,stream=None,body_path=None,headers_sent={'User-Agent':'VoynichAI bounded historical metadata research','Accept':'application/json, text/json, text/plain','Accept-Encoding':'identity'},redirects_followed=0,proxy_handler='EMPTY_DIRECT_NO_PROXY',credentials_or_cookies=False)
    try:
        req=Request(r['url'],headers=r['headers_sent'],method='GET')
        try:response=build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=45)
        except HTTPError as e:response=e
        with response:
            r.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),content_type=response.headers.get_content_type(),content_encoding=response.headers.get('Content-Encoding','identity'))
            length=response.headers.get('Content-Length');r['stream']=retain_http_entity(response,dest,byte_cap=CAP,expected_length=int(length) if length is not None else None)
    except Exception as e:r['error']=repr(e);write(f'{RAW}/{i:02d}_outer_error.json',exception_graph(e))
    if dest.exists():r.update(body_path=dest.relative_to(R).as_posix(),bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
    r['finished_utc']=now();write(f'{OUT}/{i:02d}_receipt.json',r)
def main():
    start=time.monotonic();verify();(R/OUT).mkdir(exist_ok=False);(R/RAW).mkdir(parents=True,exist_ok=False)
    selection=source_token(parent_source());write(OUT+'/source_selection.json',dict(utc=now(),**selection))
    write(OUT+'/start.json',dict(utc=now(),parent_pid=os.getpid(),max_GETs=3,deadline_seconds=480))
    plans=[];completed=[];stop=None
    if not selection['ready']:stop='SOURCE_TOKEN_NOT_READY'
    else:plans=[dict(index=0,kind='fields',url=request_url(0,selection['token']))]
    i=0
    while i<len(plans):
        remaining=480-(time.monotonic()-start)
        if remaining<=0:stop='TOTAL_DEADLINE';break
        plan=plans[i];write(f'{OUT}/{i:02d}_plan.json',plan)
        s=supervise([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--request',str(i)],f'{OUT}/{i:02d}_child_launch.json',min(120,remaining));write(f'{OUT}/{i:02d}_supervisor.json',s)
        if s['timeout'] or s['returncode']!=0:stop='CHILD_FAILED_OR_TIMEOUT';break
        r=read(f'{OUT}/{i:02d}_receipt.json');body=b''
        if r['body_path']:
            assert r['body_path']==f'{RAW}/{i:02d}_entity.bin';body=(R/r['body_path']).read_bytes()
        a=analyze(i,r,body,plan['url']);write(f'{OUT}/{i:02d}_analysis.json',a);completed.append(dict(index=i,P1=a['P1'],P2=a['P2']))
        stop=stop_gate(r,body)
        if stop:break
        if i==0:
            if not a.get('title_field_ready'):stop='FIELD_GATE_NOT_READY';break
            write(OUT+'/query_gate.json',dict(utc=now(),title_field_ready=True,source_analysis=f'{OUT}/00_analysis.json',fixed_logical_titles=TITLES))
            for j,title in enumerate(TITLES,1):plans.append(dict(index=j,kind='query',logical_title=title,url=request_url(j,selection['token'])))
        i+=1
    elapsed=time.monotonic()-start
    write(OUT+'/summary.json',dict(utc=now(),plans=plans,completed=completed,stop_reason=stop,seconds=elapsed,parent_deadline_exceeded=elapsed>480,all_owned_children_ended=True,item_body_image_or_vocabulary_requests=0,followup_outside_fixed_plan=0,native_or_protected_body=False))
    print(json.dumps(dict(stop=stop,completed=completed,seconds=elapsed,planned_requests=len(plans))))
if __name__=='__main__':worker(int(sys.argv[2])) if len(sys.argv)>1 and sys.argv[1]=='--request' else main()
