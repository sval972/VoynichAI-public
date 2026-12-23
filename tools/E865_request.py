from pathlib import Path
import sys,os,json
from urllib.request import Request,build_opener,HTTPRedirectHandler,ProxyHandler
from urllib.error import HTTPError
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E865_io as io
from tools.E865_contract import ASSET,HEADERS,plan
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
class NoRedirect(HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):return None
out,raw=sys.argv[1:];assert not io.synthetic(out) and not io.synthetic(raw);io.verify();io.assert_launch_permit();a=plan(io.read(out+'/plan.json'),out,raw);permission=io.read('data/metadata/E865_network_permission.json');assert a['URL']in permission['approved_exact_URLs'] and permission['sandbox_permissions']=='require_escalated'
io.write(out+'/network_00_start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),index=0,url=a['URL'],request_attempts=1));dest=io.local(raw+'/00_entity.bin');r=dict(utc=io.now(),index=0,url=a['URL'],method='GET',request_attempts=1,headers_sent=HEADERS,redirects_followed=0,credentials_or_cookies=False,proxy_handler='EMPTY_DIRECT_NO_PROXY',error=None,stream=None,body_path=None)
try:
 req=Request(a['URL'],headers=HEADERS,method='GET')
 try:response=build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=45)
 except HTTPError as e:response=e
 with response:
  r.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),content_type=response.headers.get_content_type(),content_encoding=response.headers.get('Content-Encoding','identity'));length=response.headers.get('Content-Length');r['stream']=retain_http_entity(response,dest,byte_cap=a['cap'],expected_length=int(length) if length is not None else None)
except Exception as error:
 path=raw+'/00_outer_error.json';io.write(path,exception_graph(error));r.update(error=repr(error),outer_error_graph=dict(path=path,sha256=io.sha(path)))
if dest.exists():r.update(body_path=raw+'/00_entity.bin',bytes=dest.stat().st_size,sha256=io.sha(raw+'/00_entity.bin'))
r['finished_utc']=io.now();io.write(out+'/receipt_00.json',r);print(json.dumps(dict(status=r.get('status'),bytes=r.get('bytes',0),request_ended=True)))
