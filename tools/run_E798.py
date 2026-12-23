from pathlib import Path
from urllib.request import Request,build_opener,ProxyHandler
from urllib.error import HTTPError
import sys,json,hashlib,os,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_E789 import write,read,now,supervise,NoRedirect
from tools.E798_contract import query_url,metadata_url,select,analyze,stop_gate,CAP
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
OUT='results/E798/v1/run';RAW='data/raw/external_methods/E798'
def verify():
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/E798_{name}.json')['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p

def worker(i):
    verify();plan=read(f'{OUT}/{i:02d}_plan.json')
    assert type(i) is int and i in range(4) and plan['index']==i
    assert plan['url']==(query_url(i) if i<2 else metadata_url(plan['identifier']))
    if i>=2:assert read(OUT+'/selection.json')['selected_identifiers'][i-2]==plan['identifier']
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
    write(OUT+'/start.json',dict(utc=now(),parent_pid=os.getpid(),max_GETs=4,deadline_seconds=600))
    plans=[dict(index=i,kind='catalogue',url=query_url(i)) for i in range(2)]
    slots=[{},{}];completed=[];analyses=[];stop=None;i=0;chosen=None
    while i<len(plans):
        remaining=600-(time.monotonic()-start)
        if remaining<=0:stop='TOTAL_DEADLINE';break
        plan=plans[i];write(f'{OUT}/{i:02d}_plan.json',plan)
        sup=supervise([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--request',str(i)],f'{OUT}/{i:02d}_child_launch.json',min(120,remaining));write(f'{OUT}/{i:02d}_supervisor.json',sup)
        if sup['timeout'] or sup['returncode']!=0:stop='CHILD_FAILED_OR_TIMEOUT';break
        r=read(f'{OUT}/{i:02d}_receipt.json');body=b''
        if r['body_path']:
            assert r['body_path']==f'{RAW}/{i:02d}_entity.bin';body=(R/r['body_path']).read_bytes()
        a=analyze(i,r,body,plan['url'],plan.get('identifier'));write(f'{OUT}/{i:02d}_analysis.json',a)
        completed.append(dict(index=i,P1=a['P1'],P2=a['P2']));analyses.append(dict(index=i,kind=plan['kind'],identifier=plan.get('identifier'),analysis=a))
        if i<2:slots[i]=a
        stop=stop_gate(r,body)
        if stop:break
        if i==1:
            chosen=select(slots);write(OUT+'/selection.json',dict(utc=now(),**chosen))
            if not chosen['catalogue_pair_ready']:stop='CATALOGUE_PAIR_NOT_READY';break
            if not chosen['selected_identifiers']:stop='NO_QUALIFIED_HOLDING_IDS';break
            for j,identifier in enumerate(chosen['selected_identifiers'],2):plans.append(dict(index=j,kind='metadata',identifier=identifier,url=metadata_url(identifier)))
        i+=1
    elapsed=time.monotonic()-start
    lead=any(x['analysis'].get('P3')=='VOLUME2_PDF_METADATA_LEAD_ONLY' for x in analyses)
    write(OUT+'/ledger.json',dict(analyses=analyses,selection=chosen,source_role='Catalogue and holding metadata DEVELOPMENT only',file_downloads=0))
    summary=dict(utc=now(),plans=plans,completed=completed,stop_reason=stop,seconds=elapsed,parent_deadline_exceeded=elapsed>600,all_owned_children_ended=True,qualified_volume2_metadata_lead=lead,fixed_direct_Bandini_lookup_closed=not lead,PDF_or_file_downloads=0,image_views=0,native_or_protected_body=False)
    write(OUT+'/summary.json',summary)
    print(json.dumps({k:summary[k] for k in ['stop_reason','seconds','qualified_volume2_metadata_lead','fixed_direct_Bandini_lookup_closed']}))
if __name__=='__main__':worker(int(sys.argv[2])) if len(sys.argv)>1 and sys.argv[1]=='--request' else main()
