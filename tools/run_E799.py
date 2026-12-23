from pathlib import Path
from urllib.request import Request,build_opener,HTTPRedirectHandler,ProxyHandler
from urllib.error import HTTPError
import sys,os,json,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E799_io import *
from tools.E799_contract import select,initial_url,decision
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def worker(i):
    verify();s=read(BASE+'/selection.json');url=initial_url(s) if i==0 else read(BASE+'/00_decision.json')['redirect_target']
    assert i in [0,1] and url
    write(BASE+f'/{i:02}_network_start.json',dict(utc=now(),pid=os.getpid(),parent_pid=os.getppid(),url=url,index=i))
    dest=local(RAW+f'/{i:02}_entity.bin')
    r=dict(utc=now(),url=url,method='GET',GET_attempts=1,error=None,stream=None,body_path=None,headers_sent={'User-Agent':'VoynichAI bounded historical catalogue research','Accept':'application/pdf','Accept-Encoding':'identity'},proxy_handler='EMPTY_DIRECT_NO_PROXY',credentials_or_cookies=False)
    try:
        req=Request(url,headers=r['headers_sent'],method='GET')
        try:response=build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=45)
        except HTTPError as e:response=e
        with response:
            r.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),content_type=response.headers.get_content_type(),content_encoding=response.headers.get('Content-Encoding','identity'))
            length=response.headers.get('Content-Length');cap=65536 if 300<=response.status<400 else 12582912
            r['stream']=retain_http_entity(response,dest,byte_cap=cap,expected_length=int(length) if length is not None else None)
    except Exception as e:r['error']=repr(e);write(RAW+f'/{i:02}_outer_error.json',exception_graph(e))
    if dest.exists():r.update(body_path=dest.relative_to(R).as_posix(),bytes=dest.stat().st_size,sha256=sha(dest.relative_to(R).as_posix()))
    r['finished_utc']=now();write(BASE+f'/{i:02}_receipt.json',r)
def main():
    start=time.monotonic();verify();local(BASE).mkdir(parents=True,exist_ok=False);local(RAW).mkdir(parents=True,exist_ok=False)
    s=select(read('results/E798/v1/independent_audit.json')['requests']);reg=read('data/metadata/E799_preregistration.json')
    assert s['ready'] and s['entry']==reg['metadata_file_entry'] and initial_url(s)==reg['initial_URL_hypothesis']
    write(BASE+'/selection.json',s);write(BASE+'/start.json',dict(utc=now(),parent_pid=os.getpid(),deadline_seconds=480))
    children=[];requests=0;ready=False
    for i in range(2):
        requests+=1;stem=BASE+f'/{i:02}_network'
        result=owned([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--request',str(i)],stem,min(180,480-(time.monotonic()-start)));children.append(result);write(stem+'_supervisor.json',result)
        if result['timeout'] or result['returncode']!=0:break
        r=read(BASE+f'/{i:02}_receipt.json');body=local(r['body_path']).read_bytes() if r['body_path'] else b''
        d=decision(r,body,s,r['url']);write(BASE+f'/{i:02}_decision.json',d)
        if d['PDF_entity_ready']:ready=True;break
        if i or not d['redirect_target']:break
    write(BASE+'/network_summary.json',dict(utc=now(),planned_requests=requests,producer_PDF_ready=ready,all_owned_children_ended=all(x['child_ended'] for x in children),seconds=time.monotonic()-start))
    result=owned([sys.executable,'-X','utf8','tools/audit_E799_entity.py'],BASE+'/entity_checker',min(60,480-(time.monotonic()-start)));children.append(result);write(BASE+'/entity_checker_supervisor.json',result)
    assert result['child_ended']
    if result['returncode']!=0 or result['timeout']:raise RuntimeError('entity checker failed; stop')
    audit=read(BASE+'/entity_audit.json');container_ready=False
    if audit['PDF_ready']:
        source=audit['source_path']
        result=owned([BUNDLED,'-X','utf8','tools/E799_container.py',source,BASE+'/container.json'],BASE+'/container_child',min(60,480-(time.monotonic()-start)));children.append(result);write(BASE+'/container_supervisor.json',result)
        if not result['timeout'] and result['returncode']==0:
            result=owned([PDFINFO,str(local(source))],BASE+'/pdfinfo_child',min(30,480-(time.monotonic()-start)));children.append(result);write(BASE+'/pdfinfo_supervisor.json',result)
            if not result['timeout'] and result['returncode']==0 and result['stdout_UTF8_valid']:
                import re
                counts=re.findall(r'^Pages:\s+([0-9]+)\s*$',result['stdout'],re.M);enc=re.findall(r'^Encrypted:\s+(.+)$',result['stdout'],re.M)
                container_ready=len(counts)==1 and int(counts[0])==read(BASE+'/container.json')['page_count'] and len(enc)==1 and enc[0].strip()=='no'
    write(BASE+'/summary.json',dict(utc=now(),PDF_ready=audit['PDF_ready'],container_ready=container_ready,all_owned_children_ended=all(x['child_ended'] for x in children),seconds=time.monotonic()-start,deadline_exceeded=time.monotonic()-start>480,image_views=0))
    print(json.dumps(read(BASE+'/summary.json')))
if __name__=='__main__':worker(int(sys.argv[2])) if sys.argv[1:2]==['--request'] else main()
