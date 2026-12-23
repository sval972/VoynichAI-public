from pathlib import Path
import sys,os,time,json,hashlib
from urllib.request import Request,build_opener,ProxyHandler,HTTPRedirectHandler
from urllib.error import HTTPError
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E803_io as io
from tools.E803_contract import query_url,plan,analyze,entity_ready,CAP
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
class NoRedirect(HTTPRedirectHandler):
 def redirect_request(self,*a,**k):return None
def worker():
 io.verify();p=io.read(io.BASE+'/plan.json');assert plan(p)
 io.write(io.BASE+'/network_start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),url=p['url']))
 dest=io.local(io.RAW+'/00_entity.bin')
 r=dict(utc=io.now(),url=p['url'],method='GET',GET_attempts=1,error=None,stream=None,body_path=None,headers_sent={'User-Agent':'VoynichAI bounded historical metadata research','Accept':'application/json, text/json','Accept-Encoding':'identity'},redirects_followed=0,proxy_handler='EMPTY_DIRECT_NO_PROXY',credentials_or_cookies=False)
 try:
  request=Request(p['url'],headers=r['headers_sent'],method='GET')
  try:response=build_opener(ProxyHandler({}),NoRedirect()).open(request,timeout=45)
  except HTTPError as e:response=e
  with response:
   r.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),content_type=response.headers.get_content_type(),content_encoding=response.headers.get('Content-Encoding','identity'))
   length=response.headers.get('Content-Length')
   r['stream']=retain_http_entity(response,dest,byte_cap=CAP,expected_length=int(length) if length is not None else None)
 except Exception as e:r['error']=repr(e);io.write(io.RAW+'/00_outer_error.json',exception_graph(e))
 if dest.exists():r.update(body_path=dest.relative_to(io.R).as_posix(),bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
 r['finished_utc']=io.now();io.write(io.BASE+'/receipt.json',r)
def main():
 started=time.monotonic();io.verify();io.local(io.BASE).mkdir(parents=True,exist_ok=False);io.local(io.RAW).mkdir(parents=True,exist_ok=False)
 io.write(io.BASE+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),max_GETs=1,deadline_seconds=180))
 io.write(io.BASE+'/plan.json',dict(url=query_url(),method='GET',max_GETs=1,byte_cap=CAP,no_redirect=True))
 cmd=[sys.executable,'-X','utf8',str(io.local('tools/run_E803.py')),'--request']
 sup=io.owned(cmd,io.BASE+'/network',min(120,180-(time.monotonic()-started)));io.write(io.BASE+'/network_supervisor.json',sup)
 checker=[sys.executable,'-X','utf8',str(io.local('tools/audit_E803.py')),'--entity']
 cs=io.owned(checker,io.BASE+'/entity_checker',min(30,180-(time.monotonic()-started)));io.write(io.BASE+'/entity_checker_supervisor.json',cs)
 ready=False;a=None;stop='ENTITY_CHECK_FAILED_OR_TIMEOUT'
 if cs['returncode']==0 and not cs['timeout']:
  entity=io.read(io.BASE+'/entity_audit.json');ready=entity['JSON_ready']
  if ready:
   assert sup['child_ended'] and not sup['timeout'] and sup['returncode']==0
   body=io.local(entity['source_path']).read_bytes();assert entity_ready(io.read(io.BASE+'/receipt.json'),body)
   a=analyze(body);io.write(io.BASE+'/analysis.json',dict(utc=io.now(),after_entity_checker_terminal=True,analysis=a))
   stop='ONE_QUERY_COMPLETED_NO_FOLLOWUP'
  else:stop='TRANSPORT_NOT_READY_NO_PARSE'
 ledger=dict(transport_ready=ready,analysis=a,source_role='Primary digitizer catalogue metadata DEVELOPMENT only',file_or_item_requests=0)
 io.write(io.BASE+'/ledger.json',ledger);elapsed=time.monotonic()-started
 io.write(io.BASE+'/summary.json',dict(utc=io.now(),seconds=elapsed,parent_deadline_exceeded=elapsed>180,stop_reason=stop,JSON_ready=ready,parser_executed=a is not None,all_owned_children_ended=sup['child_ended'] and cs['child_ended'],fixed_query_closed=True,followup_requests=0,original_or_native_or_protected_body=False))
 print(json.dumps(dict(stop=stop,seconds=elapsed,JSON_ready=ready,P3=a['P3'] if a else 'NOT_READY')))
if __name__=='__main__':worker() if sys.argv[1:]==['--request'] else main() if not sys.argv[1:] else (_ for _ in ()).throw(ValueError('mode'))
