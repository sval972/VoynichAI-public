from pathlib import Path
from urllib.request import Request,build_opener,HTTPRedirectHandler,ProxyHandler
from urllib.error import HTTPError
import sys,os,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E850_io as io,E850_contract as p
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
class NoRedirect(HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):return None
def request(asset,out,raw):
 io.verify();assert out==io.BASE+'/run' and raw==io.RAW and type(asset)is int and asset in [0,1];a=p.check_plan(io.read(out+'/plan.json'),out)[asset]
 if asset:assert io.read(out+'/analysis_00.json')['value']['ready']is True and io.read(out+'/asset_00_audit.json')['value']['ready']is True
 io.write(out+f'/network_{asset:02}_start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),asset=asset,initial_URL=a['initial_URL']));url=a['initial_URL'];seen=[];hops=[];final=None;reason=None
 for hop in range(3):
  assert p.safe_url(url,a) and url not in seen;seen.append(url);hops.append(hop);name=f'{asset:02}_{hop:02}';io.write(out+'/hop_'+name+'_start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),asset=asset,hop=hop,url=url,request_attempts=1))
  dest=raw+'/'+name+'_entity.bin';r=dict(utc=io.now(),asset=asset,hop=hop,url=url,method='GET',request_attempts=1,headers_sent=p.HEADERS,redirects_followed_automatically=0,credentials_or_cookies=False,proxy_handler='EMPTY_DIRECT_NO_PROXY',error=None,stream=None,body_path=None)
  try:
   req=Request(url,headers=p.HEADERS,method='GET')
   try:response=build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=45)
   except HTTPError as error:response=error
   with response:
    r.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),locations=response.headers.get_all('Location',[]),content_type=response.headers.get_content_type(),content_encoding=response.headers.get('Content-Encoding','identity'));length=response.headers.get('Content-Length');r['stream']=retain_http_entity(response,io.local(dest),byte_cap=a['cap'] if response.status==200 else 65536,expected_length=int(length) if length is not None else None)
  except Exception as error:
   path=raw+'/'+name+'_outer_error.json';io.write(path,exception_graph(error));r.update(error=repr(error),outer_error_graph=dict(path=path,sha256=io.sha(path)))
  b=io.local(dest).read_bytes() if io.local(dest).exists() else b''
  if io.local(dest).exists():r.update(body_path=dest,bytes=len(b),sha256=io.sha(dest))
  r['finished_utc']=io.now();io.write(out+'/receipt_'+name+'.json',r)
  if not p.transfer_ready(r,b,a):reason='TRANSFER_NOT_READY';break
  if r['status']==200:final=hop;reason='FINAL_RESPONSE_RETAINED';break
  if r['status']not in p.REDIRECTS:reason='SOURCE_STATUS_NOT_READY';break
  if hop==2:reason='REDIRECT_LIMIT';break
  target=p.redirect(url,r['locations'],a,seen)
  if target is None:reason='DISALLOWED_REDIRECT';break
  url=target
 io.write(out+f'/network_{asset:02}_completion.json',dict(utc=io.now(),asset=asset,request_hops=hops,final_hop=final,stop_reason=reason,all_response_contexts_closed=True));print(json.dumps(dict(asset=asset,GETs=len(hops),stop_reason=reason)))
if __name__=='__main__':a,out,raw=sys.argv[1:];request(int(a),out,raw)
