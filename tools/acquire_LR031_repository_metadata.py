from pathlib import Path
from datetime import datetime,timezone
import urllib.request,urllib.error,json,sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/LR031_scope_registration.json');assert sha(reg['scope'])==reg['scope_sha256'];R=Path('results/LR031');R.mkdir(exist_ok=True);raw=Path('literature/raw/LR031');raw.mkdir(exist_ok=True);out=R/'metadata_request_receipts.json';assert not out.exists();receipts=[];overall=0
def fetch(label,url):
 global overall
 assert len(receipts)<3;start=time.perf_counter();receipt=dict(label=label,requested_url=url,started_utc=datetime.now(timezone.utc).isoformat(),ordinary_public_TLS_verified=True,no_authentication_or_bypass=True,request_headers={'User-Agent':'VoynichAI-public-source-review','Accept':'application/vnd.github+json'});payload=None
 try:
  req=urllib.request.Request(url,headers=receipt['request_headers'])
  with urllib.request.urlopen(req,timeout=120) as response:
   body=response.read(reg['maximum_file_bytes']+1);assert len(body)<=reg['maximum_file_bytes'];overall+=len(body);assert overall<=reg['maximum_total_body_bytes'];p=raw/(label+'.json');assert not p.exists();p.write_bytes(body);receipt.update(status=response.status,resolved_url=response.url,headers=dict(response.headers),path=p.as_posix(),bytes=len(body),sha256=sha(p));payload=json.loads(body)
 except urllib.error.HTTPError as exc:
  body=exc.read(reg['maximum_file_bytes']+1);assert len(body)<=reg['maximum_file_bytes'];overall+=len(body);p=raw/(label+'_HTTP_error.json');assert not p.exists();p.write_bytes(body);receipt.update(status=exc.code,error_type=type(exc).__name__,headers=dict(exc.headers),path=p.as_posix(),bytes=len(body),sha256=sha(p),error=str(exc))
 except Exception as exc:receipt.update(error_type=type(exc).__name__,error=str(exc))
 receipt['seconds']=time.perf_counter()-start;receipts.append(receipt);dump(out,dict(requests=receipts,ordinary_requests=len(receipts),retained_body_bytes=overall,no_native_file_bodies=True));return payload
base='https://api.github.com/repos/lrozanova/voynich-units';main=fetch('main_commit_metadata',base+'/commits/main')
quoted=fetch('quoted_snapshot_metadata',base+'/commits/66f8adaadc120f93e8a4c906685ba66a9d3ab847')
if main and isinstance(main.get('sha'),str):
 tree=fetch('resolved_main_tree_metadata',base+'/git/trees/'+main['sha']+'?recursive=1');dump(R/'repository_identity.json',dict(main_commit=main['sha'],quoted_snapshot='66f8adaadc120f93e8a4c906685ba66a9d3ab847',quoted_snapshot_resolved=None if not quoted else quoted.get('sha'),tree_resolved=None if not tree else tree.get('sha'),tree_truncated=None if not tree else tree.get('truncated'),no_native_file_bodies=True))
print(dict(metadata_requests=len(receipts),retained_body_bytes=overall,main_resolved=None if not main else main.get('sha')))
