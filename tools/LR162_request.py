from pathlib import Path
from urllib.request import Request,build_opener,HTTPRedirectHandler,ProxyHandler
from urllib.error import HTTPError
import sys,os,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import LR162_io as io
from tools.LR162_contract import URLS,CAP,HEADERS,plan
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
class NoRedirect(HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):return None

def authorize(index,out,raw):
 io.verify();assert out==io.BASE+'/run' and raw==io.RAW;io.assert_launch_permit();permission=io.read('data/metadata/LR162_network_permission.json');assert permission['approved_exact_URLs']==URLS and permission['sandbox_permissions']=='require_escalated'
 assert type(index)is int and 0<=index<len(URLS) and plan(io.read(out+'/plan.json'));return True

def request(index,out,raw):
 authorize(index,out,raw);stem=f'{index:02}';url=URLS[index];io.write(out+'/network_'+stem+'_start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),index=index,url=url,request_attempts=1))
 dest=io.local(raw+'/'+stem+'_entity.bin');r=dict(utc=io.now(),index=index,url=url,method='GET',request_attempts=1,headers_sent=HEADERS,redirects_followed=0,credentials_or_cookies=False,proxy_handler='EMPTY_DIRECT_NO_PROXY',error=None,stream=None,body_path=None)
 try:
  req=Request(url,headers=HEADERS,method='GET')
  try:response=build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=45)
  except HTTPError as e:response=e
  with response:
   r.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),content_type=response.headers.get_content_type(),content_encoding=response.headers.get('Content-Encoding','identity'));length=response.headers.get('Content-Length');r['stream']=retain_http_entity(response,dest,byte_cap=CAP,expected_length=int(length) if length is not None else None)
 except Exception as error:
  path=raw+'/'+stem+'_outer_error.json';io.write(path,exception_graph(error));r.update(error=repr(error),outer_error_graph=dict(path=path,sha256=io.sha(path)))
 if dest.exists():r.update(body_path=raw+'/'+stem+'_entity.bin',bytes=dest.stat().st_size,sha256=io.sha(raw+'/'+stem+'_entity.bin'))
 r['finished_utc']=io.now();io.write(out+'/receipt_'+stem+'.json',r);print(json.dumps(dict(index=index,request_ended=True,status=r.get('status'),retained_bytes=r.get('bytes',0))))
if __name__=='__main__':index,out,raw=sys.argv[1:];request(int(index),out,raw)
