from pathlib import Path
import sys,os,time,json,hashlib
from urllib.request import Request,build_opener,ProxyHandler,HTTPRedirectHandler
from urllib.error import HTTPError
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E804_io as io
from tools.E804_contract import url,IDS,plan,analyze,entity_ready,CAP
class NoRedirect(HTTPRedirectHandler):
 def redirect_request(self,*a,**k):return None
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
def base(i):return io.BASE+f'/slot_{i:02d}'
def worker(i):
 io.verify();b=base(i);p=io.read(b+'/plan.json');assert plan(p) and p['index']==i
 io.write(b+'/network_start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),url=p['url'],index=i))
 dest=io.local(io.RAW+f'/{i:02d}_entity.bin')
 r=dict(utc=io.now(),url=p['url'],index=i,method='GET',GET_attempts=1,error=None,stream=None,body_path=None,headers_sent={'User-Agent':'VoynichAI bounded historical metadata research','Accept':'application/json, text/json','Accept-Encoding':'identity'},redirects_followed=0,proxy_handler='EMPTY_DIRECT_NO_PROXY',credentials_or_cookies=False)
 try:
  req=Request(p['url'],headers=r['headers_sent'],method='GET')
  try:response=build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=45)
  except HTTPError as e:response=e
  with response:
   r.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),content_type=response.headers.get_content_type(),content_encoding=response.headers.get('Content-Encoding','identity'))
   length=response.headers.get('Content-Length');r['stream']=retain_http_entity(response,dest,byte_cap=CAP,expected_length=int(length) if length is not None else None)
 except Exception as e:r['error']=repr(e);io.write(io.RAW+f'/{i:02d}_outer_error.json',exception_graph(e))
 if dest.exists():r.update(body_path=dest.relative_to(io.R).as_posix(),bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
 r['finished_utc']=io.now();io.write(b+'/receipt.json',r)
def main():
 started=time.monotonic();io.verify();io.local(io.BASE).mkdir(parents=True,exist_ok=False);io.local(io.RAW).mkdir(parents=True,exist_ok=False)
 io.write(io.BASE+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),max_GETs=2,deadline_seconds=300))
 rows=[];stop=None
 for i in range(2):
  remaining=300-(time.monotonic()-started)
  if remaining<=0:stop='TOTAL_DEADLINE';break
  b=base(i);io.local(b).mkdir(exist_ok=False);io.write(b+'/plan.json',dict(index=i,identifier=IDS[i],url=url(i),method='GET',max_GETs=1,byte_cap=CAP,no_redirect=True))
  cmd=[sys.executable,'-X','utf8',str(io.local('tools/run_E804.py')),'--request',str(i)]
  sup=io.owned(cmd,b+'/network',min(120,remaining));io.write(b+'/network_supervisor.json',sup)
  remaining=300-(time.monotonic()-started)
  if remaining<=0:stop='TOTAL_DEADLINE';break
  checker=[sys.executable,'-X','utf8',str(io.local('tools/audit_E804.py')),'--entity',str(i)]
  cs=io.owned(checker,b+'/entity_checker',min(30,remaining));io.write(b+'/entity_checker_supervisor.json',cs)
  ready=False;a=None
  if cs['returncode']!=0 or cs['timeout']:stop='ENTITY_CHECK_FAILED_OR_TIMEOUT'
  else:
   e=io.read(b+'/entity_audit.json');ready=e['JSON_ready']
   if ready:
    body=io.local(e['source_path']).read_bytes();assert entity_ready(io.read(b+'/receipt.json'),body,i)
    a=analyze(body,i);io.write(b+'/analysis.json',dict(utc=io.now(),after_entity_checker_terminal=True,analysis=a))
   else:stop='TRANSPORT_NOT_READY_NO_PARSE'
  row=dict(index=i,identifier=IDS[i],transport_ready=ready,analysis=a);rows.append(row)
  io.write(b+'/completion.json',dict(utc=io.now(),row=row,stop=stop))
  if stop:break
 elapsed=time.monotonic()-started
 ledger=dict(slots=rows,source_role='Two distinct primary digitizer item metadata records DEVELOPMENT only',file_or_body_requests=0)
 io.write(io.BASE+'/ledger.json',ledger)
 io.write(io.BASE+'/summary.json',dict(utc=io.now(),seconds=elapsed,parent_deadline_exceeded=elapsed>300,stop_reason=stop,completed_slots=[r['index'] for r in rows],all_owned_children_ended=True,fixed_metadata_scope_closed=True,followup_file_requests=0,original_or_native_or_protected_body=False))
 print(json.dumps(dict(stop=stop,seconds=elapsed,completed_slots=len(rows),P3=[r['analysis']['P3'] if r['analysis'] else 'NOT_READY_OR_UNKNOWN' for r in rows])))
if __name__=='__main__':worker(int(sys.argv[2])) if len(sys.argv)==3 and sys.argv[1]=='--request' else main() if not sys.argv[1:] else (_ for _ in ()).throw(ValueError('mode'))
