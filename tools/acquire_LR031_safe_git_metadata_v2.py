from pathlib import Path
from datetime import datetime,timezone
import urllib.request,urllib.error,json,sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/LR031_scope_registration.json');amend=load('data/metadata/LR031_metadata_amendment_v2.json');assert sha(amend['scope'])==amend['scope_sha256']
R=Path('results/LR031');raw=Path('literature/raw/LR031');out=R/'metadata_request_receipts_v2.json';assert not out.exists();old=load('results/LR031/metadata_request_receipts.json');assert old['ordinary_requests']==2;receipts=[];overall=old['retained_body_bytes']
def fetch(label,url):
 global overall
 assert len(receipts)<3;start=time.perf_counter();receipt=dict(label=label,requested_url=url,started_utc=datetime.now(timezone.utc).isoformat(),ordinary_public_TLS_verified=True,no_authentication_or_bypass=True,metadata_endpoint_without_patches=True);payload=None
 try:
  request=urllib.request.Request(url,headers={'User-Agent':'VoynichAI-public-source-review','Accept':'application/vnd.github+json'})
  with urllib.request.urlopen(request,timeout=120) as response:
   body=response.read(reg['maximum_file_bytes']+1);complete=len(body)<=reg['maximum_file_bytes'];p=raw/(label+('.json' if complete else '_partial_prefix.json'));assert not p.exists();p.write_bytes(body);overall+=len(body);receipt.update(status=response.status,resolved_url=response.url,headers=dict(response.headers),path=p.as_posix(),bytes=len(body),sha256=sha(p),complete_body=complete)
   if complete:payload=json.loads(body)
   else:receipt.update(error_type='ResponseSizeLimit',error='preserved cap+1 prefix; source incomplete and not consulted')
 except urllib.error.HTTPError as exc:
  body=exc.read(reg['maximum_file_bytes']+1);p=raw/(label+'_HTTP_error.json');assert not p.exists();p.write_bytes(body);overall+=len(body);receipt.update(status=exc.code,error_type=type(exc).__name__,path=p.as_posix(),bytes=len(body),sha256=sha(p),error=str(exc),complete_body=len(body)<=reg['maximum_file_bytes'])
 except Exception as exc:receipt.update(error_type=type(exc).__name__,error=str(exc))
 receipt['seconds']=time.perf_counter()-start;receipts.append(receipt);assert overall<=reg['maximum_total_body_bytes'];dump(out,dict(requests=receipts,ordinary_requests_this_version=len(receipts),ordinary_requests_total=2+len(receipts),retained_body_bytes_total=overall,no_native_file_bodies_on_dedicated_routes=True));return payload
quoted=load('literature/raw/LR031/quoted_snapshot_metadata.json');dump(R/'quoted_response_classification.json',dict(sha=quoted.get('sha'),file_paths_only=[f.get('filename') for f in quoted.get('files',[])],patch_present_by_path={f.get('filename'):('patch' in f) for f in quoted.get('files',[])},patch_bodies_not_consulted_or_printed=True,no_native_features=True,metadata_endpoint_v1_can_include_patches=True))
base='https://api.github.com/repos/lrozanova/voynich-units';ref=fetch('main_git_ref_v2',base+'/git/ref/heads/main')
if ref and isinstance(ref.get('object',{}).get('sha'),str):
 commit=ref['object']['sha'];meta=fetch('main_git_commit_v2',base+'/git/commits/'+commit)
 if meta and isinstance(meta.get('tree',{}).get('sha'),str):
  tree=fetch('main_git_tree_v2',base+'/git/trees/'+meta['tree']['sha']+'?recursive=1');dump(R/'repository_identity_v2.json',dict(main_commit=commit,main_tree=meta['tree']['sha'],quoted_snapshot='66f8adaadc120f93e8a4c906685ba66a9d3ab847',quoted_snapshot_resolved=quoted.get('sha'),tree_truncated=None if not tree else tree.get('truncated'),dedicated_routes_no_file_patches=True,no_native_file_body_consultation=True))
print(dict(metadata_requests_total=2+len(receipts),retained_body_bytes_total=overall))
