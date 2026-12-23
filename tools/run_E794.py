from pathlib import Path
from urllib.request import Request,build_opener,ProxyHandler
from urllib.error import HTTPError
import sys,json,hashlib,os,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_E789 import write,read,now,supervise,NoRedirect
from tools.E794_contract import selection as choose,request_url,analyze,stop_gate,CAP
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
OUT='results/E794/v1/run';RAW='data/raw/external_methods/E794'
def parent_source():return (read('data/raw/external_methods/E791/00_entity.bin'),read('data/raw/external_methods/E789/00_entity.bin'),read('data/raw/external_methods/E792/00_entity.bin'))

def verify():
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/E794_{name}.json')['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
def worker():
    i=0
    verify();selection=choose(*parent_source());assert selection['ready'] and selection['collection_row_index']==9 and selection['query_record_index']==0 and selection['pointer']==607275 and selection['token']=='plutei'
    plan=read(f'{OUT}/{i:02d}_plan.json');assert type(i) is int and i==0 and plan['index']==i and plan['url']==request_url(selection['token'],selection['pointer'])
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
    selection=choose(*parent_source());write(OUT+'/source_selection.json',dict(utc=now(),**selection))
    write(OUT+'/start.json',dict(utc=now(),parent_pid=os.getpid(),max_GETs=1,deadline_seconds=180))
    stop=None;analysis=None;ended=True
    if not selection['ready']:stop='SOURCE_GATE_NOT_READY'
    else:
        plan=dict(index=0,kind='compound_structure_metadata',url=request_url(selection['token'],selection['pointer']))
        write(OUT+'/00_plan.json',plan)
        sup=supervise([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--request'],OUT+'/00_child_launch.json',min(120,180-(time.monotonic()-start)))
        write(OUT+'/00_supervisor.json',sup);ended=sup['child_ended']
        if sup['timeout'] or sup['returncode']!=0:stop='CHILD_FAILED_OR_TIMEOUT'
        else:
            r=read(OUT+'/00_receipt.json');body=b''
            if r['body_path']:
                assert r['body_path']==RAW+'/00_entity.bin';body=(R/r['body_path']).read_bytes()
            analysis=analyze(r,body,plan['url'],selection['pointer']);write(OUT+'/00_analysis.json',analysis)
            stop=stop_gate(r,body) or 'ONE_STRUCTURE_REQUEST_COMPLETED_NO_FOLLOWUP'
    elapsed=time.monotonic()-start
    write(OUT+'/summary.json',dict(utc=now(),stop_reason=stop,analysis=analysis,all_owned_children_ended=ended,seconds=elapsed,parent_deadline_exceeded=elapsed>180,max_GETs=1,followup_requests=0,manuscript_body_OCR_vocabulary_or_image_requests=0,native_or_protected_body=False))
    print(json.dumps(dict(stop=stop,seconds=elapsed,all_owned_children_ended=ended,P1=analysis['P1'] if analysis else None)))
if __name__=='__main__':worker() if sys.argv[1:]==['--request'] else main()
