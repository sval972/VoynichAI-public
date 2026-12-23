from pathlib import Path
from urllib.request import Request,build_opener,HTTPRedirectHandler,ProxyHandler
from urllib.error import HTTPError
import sys,os,json,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E814_io as io
from tools.E814_contract import selection,plan,decision,count_info,CAP,ERROR_CAP
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
class NoRedirect(HTTPRedirectHandler):
 def redirect_request(self,*a,**k):return None
def worker(i):
 io.verify();s=io.read(io.BASE+'/selection.json');p=io.read(io.BASE+f'/{i:02d}_plan.json');assert plan(p,s) and p['index']==i
 if i==1:
  prior=io.read(io.BASE+'/00_entity_audit.json');sup=io.read(io.BASE+'/00_entity_checker_supervisor.json')
  assert prior['redirect_target']==p['url'] and sup['child_ended'] and sup['returncode']==0 and not sup['timeout'] and prior['utc']<=sup['utc']
 io.write(io.BASE+f'/{i:02d}_network_start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),index=i,url=p['url']))
 dest=io.local(io.RAW+f'/{i:02d}_entity.bin');r=dict(utc=io.now(),index=i,url=p['url'],method='GET',GET_attempts=1,error=None,stream=None,body_path=None,headers_sent={'User-Agent':'VoynichAI bounded historical PDF research','Accept':'application/pdf','Accept-Encoding':'identity'},proxy_handler='EMPTY_DIRECT_NO_PROXY',credentials_or_cookies=False,redirects_followed=0)
 try:
  req=Request(p['url'],headers=r['headers_sent'],method='GET')
  try:response=build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=45)
  except HTTPError as e:response=e
  with response:
   r.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),content_type=response.headers.get_content_type(),content_encoding=response.headers.get('Content-Encoding','identity'))
   length=response.headers.get('Content-Length');cap=CAP if response.status==200 else ERROR_CAP
   r['stream']=retain_http_entity(response,dest,byte_cap=cap,expected_length=int(length) if length is not None else None)
 except Exception as e:r['error']=repr(e);io.write(io.RAW+f'/{i:02d}_outer_error.json',exception_graph(e))
 if dest.exists():r.update(body_path=dest.relative_to(io.R).as_posix(),bytes=dest.stat().st_size,sha256=io.sha(dest.relative_to(io.R).as_posix()))
 r['finished_utc']=io.now();io.write(io.BASE+f'/{i:02d}_receipt.json',r)
def main():
 begun=time.monotonic();io.verify();io.local(io.BASE).mkdir(parents=True,exist_ok=False);io.local(io.RAW).mkdir(parents=True,exist_ok=False)
 s=selection(io.read('data/metadata/E814_preregistration.json'));io.write(io.BASE+'/selection.json',s);io.write(io.BASE+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),deadline_seconds=420,max_GETs=2))
 children=[];completed=[];ready=False;source=None;stop=None;target=s['initial_URL'];count=None;container_ready=False
 def owned(command,stem,cap):
  remaining=420-(time.monotonic()-begun)
  if remaining<=0:raise TimeoutError('parent deadline before launch')
  value=io.owned(command,stem,min(cap,remaining));children.append(value);io.write(stem+'_supervisor.json',value);return value
 try:
  for i in range(2):
   io.write(io.BASE+f'/{i:02d}_plan.json',dict(index=i,url=target,method='GET',max_GETs=1,no_redirect=True))
   net=owned([sys.executable,'-X','utf8',str(io.local('tools/run_E814.py')),'--request',str(i)],io.BASE+f'/{i:02d}_network',120)
   if net['returncode']==0 and not net['timeout']:
    r=io.read(io.BASE+f'/{i:02d}_receipt.json');body=io.local(r['body_path']).read_bytes() if r['body_path'] else b''
    io.write(io.BASE+f'/{i:02d}_decision.json',dict(utc=io.now(),decision=decision(r,body,s,target)))
   checker=owned([sys.executable,'-X','utf8',str(io.local('tools/audit_E814.py')),'--entity',str(i)],io.BASE+f'/{i:02d}_entity_checker',30)
   if checker['returncode']!=0 or checker['timeout']:stop='ENTITY_CHECK_FAILED_OR_TIMEOUT';break
   a=io.read(io.BASE+f'/{i:02d}_entity_audit.json');completed.append(i)
   if a['PDF_ready']:ready=True;source=a['source_path'];break
   if i==0 and a['redirect_target']:
    target=a['redirect_target'];continue
   stop='NO_READY_PDF_OR_QUALIFIED_NEXT_DELIVERY';break
  count=None;container_ready=False
  if ready:
   parser=owned([io.BUNDLED,'-X','utf8','tools/E814_container.py',source,io.BASE+'/container.json'],io.BASE+'/container_child',30)
   if parser['returncode']==0 and not parser['timeout']:
    c=io.read(io.BASE+'/container.json');count=c['page_count']
    info=owned([io.PDFINFO,str(io.local(source))],io.BASE+'/pdfinfo_child',30)
    if info['returncode']==0 and not info['timeout'] and info['stdout_UTF8_valid']:
     d=count_info(info['stdout']);container_ready=bool(d['ready'] and d['page_count']==count and c['unencrypted'] is True and c['no_text_or_page_reading'] is True)
 except TimeoutError:stop='TOTAL_DEADLINE';container_ready=False
 elapsed=time.monotonic()-begun
 io.write(io.BASE+'/summary.json',dict(utc=io.now(),PDF_ready=ready,source_path=source,container_ready=container_ready,page_count=count,completed_entity_slots=completed,stop_reason=stop,all_owned_children_ended=all(c['child_ended'] for c in children),seconds=elapsed,deadline_exceeded=elapsed>420,no_text_or_geometry_or_render_or_views=True,printed_identity='UNVERIFIED_CATALOGUE_CANDIDATE_ONLY'))
 print(json.dumps(dict(PDF_ready=ready,container_ready=container_ready,page_count=count,stop=stop,seconds=elapsed)))
if __name__=='__main__':worker(int(sys.argv[2])) if len(sys.argv)==3 and sys.argv[1]=='--request' else main() if not sys.argv[1:] else (_ for _ in ()).throw(ValueError('mode'))
