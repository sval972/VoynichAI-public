from pathlib import Path
from datetime import datetime,timezone
import sys,time,urllib.request,urllib.error,re,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E464_capped_metadata import resource_allowed,copy_body
p=load('data/metadata/E531_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E531/v1');raw=Path('data/raw/E531_image_archive_probe');o.mkdir(parents=True,exist_ok=False);raw.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_E464_capped_metadata'],capture_output=True,text=True);(o/'transport_fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0;url=p['file']['links']['self'];receipts=[]
class Redirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  if not resource_allowed(url,newurl):raise ValueError('Redirect outside exact resource')
  return super().redirect_request(req,fp,code,msg,headers,newurl)
for method in ['HEAD','GET']:
 request_start=time.monotonic();r=dict(method=method,url=url,started_utc=datetime.now(timezone.utc).isoformat(),status='NOT_READY',request_headers={'Accept-Encoding':'identity'});response=None
 if method=='GET':r['request_headers']['Range']='bytes=0-1048575'
 try:
  req=urllib.request.Request(url,method=method,headers={'User-Agent':'VoynichAI bounded public range readiness probe',**r['request_headers']})
  try:response=urllib.request.build_opener(Redirect()).open(req,timeout=30)
  except urllib.error.HTTPError as e:response=e
  headers_time=time.monotonic();r.update(HTTP_status=response.status,headers=dict(response.headers),seconds_to_headers=headers_time-request_start)
  with response:
   if method=='HEAD':
    if response.status==200:r['status']='HEAD_METADATA_ONLY'
   else:
    r['full_object_checksum_not_verified']=True
    if response.status!=206:r['reason']='RANGE_NOT_206_CLOSED_WITHOUT_BODY'
    else:
     content_range=response.headers.get('Content-Range','');expected=f"bytes 0-1048575/{p['file']['size']}";assert content_range==expected and response.headers.get('Content-Encoding','identity').lower()=='identity';part=raw/'bytes_0_1048575.bin.partial';target=raw/'bytes_0_1048575.bin';body_start=time.monotonic()
     with part.open('xb') as f:copy_body(response,f,1048576,start+120)
     elapsed=time.monotonic()-body_start;assert part.stat().st_size==1048576;part.rename(target);r.update(status='RANGE_PROBE_READY',raw_path=target.as_posix(),sha256=sha(target),received_bytes=1048576,body_seconds=elapsed,payload_only_full_duration_seconds=p['file']['size']*elapsed/1048576,timing_not_sustained_bandwidth=True)
 except Exception as e:
  r['error']=dict(type=type(e).__name__,message=str(e));part=raw/'bytes_0_1048575.bin.partial'
  if part.exists():r.update(partial_path=part.as_posix(),partial_bytes=part.stat().st_size,partial_sha256=sha(part))
 r['total_request_seconds']=time.monotonic()-request_start;receipts.append(r);dump(o/'transfer_probe_receipts.json',receipts);print(dict(method=method,status=r['status'],HTTP=r.get('HTTP_status'),seconds=r['total_request_seconds']),flush=True)
get=receipts[1];summary=dict(status=get['status'],source_object_bytes=p['file']['size'],probe_bytes=get.get('received_bytes',get.get('partial_bytes',0)),full_source_checksum_verified=False,body_seconds=get.get('body_seconds'),headers_seconds=get.get('seconds_to_headers'),payload_only_full_duration_seconds=get.get('payload_only_full_duration_seconds'),timing_from_small_sample_only=True,long_run_not_started=True,no_archive_or_native_pixels_decoded=True,body_total_seconds=time.monotonic()-start);dump(o/'summary.json',summary);print(summary,flush=True)
