from pathlib import Path
from urllib.request import Request,build_opener,HTTPRedirectHandler,ProxyHandler
from urllib.error import HTTPError
import sys,os,json,time,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E800_io as io
from tools.E800_contract import URL,CAP,plan,decision
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def worker():
    io.verify();assert plan(io.read(io.BASE+'/plan.json'));io.write(io.BASE+'/network_start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),url=URL))
    dest=io.local(io.RAW+'/00_entity.bin');r=dict(utc=io.now(),url=URL,method='GET',GET_attempts=1,error=None,stream=None,body_path=None,headers_sent={'User-Agent':'VoynichAI bounded historical PDF research','Accept':'application/pdf','Accept-Encoding':'identity'},proxy_handler='EMPTY_DIRECT_NO_PROXY',credentials_or_cookies=False,redirects_followed=0)
    try:
        request=Request(URL,headers=r['headers_sent'],method='GET')
        try:response=build_opener(ProxyHandler({}),NoRedirect()).open(request,timeout=45)
        except HTTPError as e:response=e
        with response:
            r.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),content_type=response.headers.get_content_type(),content_encoding=response.headers.get('Content-Encoding','identity'))
            length=response.headers.get('Content-Length');r['stream']=retain_http_entity(response,dest,byte_cap=CAP,expected_length=int(length) if length is not None else None)
    except Exception as e:r['error']=repr(e);io.write(io.RAW+'/00_outer_error.json',exception_graph(e))
    if dest.exists():r.update(body_path=dest.relative_to(io.R).as_posix(),bytes=dest.stat().st_size,sha256=io.sha(dest.relative_to(io.R).as_posix()))
    r['finished_utc']=io.now();io.write(io.BASE+'/receipt.json',r)
def main():
    start=time.monotonic();io.verify();io.local(io.BASE).mkdir(parents=True,exist_ok=False);io.local(io.RAW).mkdir(parents=True,exist_ok=False)
    io.write(io.BASE+'/plan.json',dict(url=URL,method='GET',max_GETs=1,byte_cap=CAP,no_redirect=True));io.write(io.BASE+'/start.json',dict(utc=io.now(),pid=os.getpid(),deadline_seconds=360));children=[]
    x=io.owned([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--request'],io.BASE+'/network',min(180,360-(time.monotonic()-start)));children.append(x);io.write(io.BASE+'/network_supervisor.json',x)
    d=None
    if not x['timeout'] and x['returncode']==0:
        r=io.read(io.BASE+'/receipt.json');body=io.local(r['body_path']).read_bytes() if r['body_path'] else b'';d=decision(r,body);io.write(io.BASE+'/decision.json',d)
    io.write(io.BASE+'/network_summary.json',dict(utc=io.now(),planned_requests=1,producer_PDF_ready=bool(d and d['PDF_ready']),all_owned_children_ended=x['child_ended']))
    x=io.owned([sys.executable,'-X','utf8','tools/audit_E800_v3.py','--entity'],io.BASE+'/entity_checker',min(60,360-(time.monotonic()-start)));children.append(x);io.write(io.BASE+'/entity_checker_supervisor.json',x)
    assert x['child_ended'] and not x['timeout'] and x['returncode']==0
    a=io.read(io.BASE+'/entity_audit.json');ready=False
    if a['PDF_ready']:
        x=io.owned([io.BUNDLED,'-X','utf8','tools/E800_container.py',a['source_path'],io.BASE+'/container.json'],io.BASE+'/container_child',min(60,360-(time.monotonic()-start)));children.append(x);io.write(io.BASE+'/container_supervisor.json',x)
        if not x['timeout'] and x['returncode']==0:
            x=io.owned([io.PDFINFO,str(io.local(a['source_path']))],io.BASE+'/pdfinfo_child',min(30,360-(time.monotonic()-start)));children.append(x);io.write(io.BASE+'/pdfinfo_supervisor.json',x)
            if not x['timeout'] and x['returncode']==0 and x['stdout_UTF8_valid']:
                counts=re.findall(r'^Pages:\s+([0-9]+)\s*$',x['stdout'],re.M);enc=re.findall(r'^Encrypted:\s+(.+)$',x['stdout'],re.M);ready=len(counts)==1 and int(counts[0])==io.read(io.BASE+'/container.json')['page_count'] and len(enc)==1 and enc[0].strip()=='no'
    io.write(io.BASE+'/summary.json',dict(utc=io.now(),PDF_ready=a['PDF_ready'],container_ready=ready,all_owned_children_ended=all(x['child_ended'] for x in children),seconds=time.monotonic()-start,deadline_exceeded=time.monotonic()-start>360,image_views=0,text_extraction=False,work_identity='UNREAD'))
    print(json.dumps(io.read(io.BASE+'/summary.json')))
if __name__=='__main__':worker() if sys.argv[1:]==['--request'] else main() if not sys.argv[1:] else (_ for _ in ()).throw(ValueError('mode'))
