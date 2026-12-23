from pathlib import Path
from urllib.request import Request,build_opener,HTTPRedirectHandler,ProxyHandler
from urllib.error import HTTPError
import sys,os,time,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E837_io as io
from tools.E837_contract import URL,CAP,plan,analyze,failed
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
OUT=io.BASE+'/run';RAW='data/raw/external_methods/E837'
HEADERS={'User-Agent':'VoynichAI bounded morphology PDF acquisition','Accept':'application/pdf','Accept-Encoding':'identity'}
class NoRedirect(HTTPRedirectHandler):
 def redirect_request(self,*a,**k):return None
def worker():
 io.verify();assert plan(io.read(OUT+'/plan.json'))
 io.write(OUT+'/network_start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),url=URL,request_attempts=1))
 dest=io.local(RAW+'/00_entity.bin');r=dict(utc=io.now(),url=URL,method='GET',request_attempts=1,headers_sent=HEADERS,redirects_followed=0,credentials_or_cookies=False,proxy_handler='EMPTY_DIRECT_NO_PROXY',error=None,stream=None,body_path=None)
 try:
  req=Request(URL,headers=HEADERS,method='GET')
  try:response=build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=45)
  except HTTPError as e:response=e
  with response:
   r.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),content_type=response.headers.get_content_type(),content_encoding=response.headers.get('Content-Encoding','identity'))
   length=response.headers.get('Content-Length');r['stream']=retain_http_entity(response,dest,byte_cap=CAP,expected_length=int(length) if length is not None else None)
 except Exception as e:
  path=RAW+'/00_outer_error.json';io.write(path,exception_graph(e));r.update(error=repr(e),outer_error_graph=dict(path=path,sha256=io.sha(path)))
 if dest.exists():r.update(body_path=RAW+'/00_entity.bin',bytes=dest.stat().st_size,sha256=io.sha(RAW+'/00_entity.bin'))
 r['finished_utc']=io.now();io.write(OUT+'/receipt.json',r)
 print(json.dumps(dict(request_ended=True,status=r.get('status'),retained_bytes=r.get('bytes',0))))
def main():
 io.verify();start=time.monotonic();io.local(OUT).mkdir(exist_ok=False);io.local(RAW).mkdir(parents=True,exist_ok=False)
 io.write(OUT+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),deadline_seconds=150,max_GETs=1))
 io.write(OUT+'/plan.json',dict(url=URL,method='GET',max_GETs=1,byte_cap=CAP,no_redirect=True))
 children=[];analysis=None;parsed=False
 net=io.owned([io.BUNDLED,'-X','utf8','tools/run_E837_v2.py','--request'],OUT+'/network',min(120,150-(time.monotonic()-start)));io.write(OUT+'/network_supervisor.json',net);children.append(net)
 if net['timeout'] or net['returncode']!=0:reason='NETWORK_CHILD_FAILED'
 elif 150-(time.monotonic()-start)<=0:reason='TOTAL_DEADLINE'
 else:
  entity=io.owned([io.BUNDLED,'-X','utf8','tools/audit_E837_v2.py','--entity'],OUT+'/entity',min(30,150-(time.monotonic()-start)));io.write(OUT+'/entity_supervisor.json',entity);children.append(entity)
  if entity['timeout'] or entity['returncode']!=0:reason='ENTITY_CHECKER_FAILED'
  elif 150-(time.monotonic()-start)<=0:reason='TOTAL_DEADLINE'
  else:
   checked=io.read(OUT+'/entity_audit.json');r=io.read(OUT+'/receipt.json');b=io.local(r['body_path']).read_bytes() if r['body_path'] else b''
   analysis=analyze(r,b) if checked['ready'] else failed('HTTP_OR_TRANSFER_NOT_READY');parsed=checked['ready']
   io.write(OUT+'/analysis.json',dict(utc=io.now(),value=analysis,producer_admission_performed=parsed));reason='PDF_ENTITY_CHECKED' if checked['ready'] else 'ENTITY_NOT_READY'
 elapsed=time.monotonic()-start
 io.write(OUT+'/summary.json',dict(utc=io.now(),seconds=elapsed,deadline_exceeded=elapsed>150,stop_reason=reason,analysis=analysis,producer_admission_performed=parsed,owned_children_started=len(children),all_owned_children_ended=all(x['child_ended'] for x in children),max_GETs=1,followups=0,file_requests=1,native_or_protected_body_requests=0,image_views=0))
 print(json.dumps(dict(stop_reason=reason,all_children_ended=True,seconds=elapsed,gates={k:analysis[k] for k in ['P1','P2','P3']} if analysis else None)))
if __name__=='__main__':worker() if sys.argv[1:]==['--request'] else main() if not sys.argv[1:] else (_ for _ in ()).throw(ValueError('mode'))
