from pathlib import Path
from datetime import datetime,timezone
import sys,json,urllib.request,urllib.error,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
scope=load('data/metadata/LR031_scope_registration.json');reg=load('data/metadata/LR031_selected_code_registration.json')
for p,h in reg['code'].items():assert sha(p)==h
raw=Path('literature/raw/LR031/code');raw.mkdir(exist_ok=True);out=Path('results/LR031/code_acquisition_receipts.json');assert not out.exists();meta=load('results/LR031/metadata_request_receipts_v2.json');requests=[];files=0;overall=meta['retained_body_bytes_total'];failed=[]
def fetch(slot,commit,phase):
 global files,overall
 assert len(requests)<19 and files<12;url=f'https://raw.githubusercontent.com/lrozanova/voynich-units/{commit}/{slot["path"]}';t=time.perf_counter();receipt=dict(slot=slot['slot'],repository_path=slot['path'],commit=commit,phase=phase,requested_url=url,started_utc=datetime.now(timezone.utc).isoformat(),ordinary_TLS_verified=True,no_authentication_or_bypass=True);success=False
 try:
  request=urllib.request.Request(url,headers={'User-Agent':'VoynichAI-public-source-review'})
  with urllib.request.urlopen(request,timeout=120) as response:
   body=response.read(scope['maximum_file_bytes']+1);complete=len(body)<=scope['maximum_file_bytes'];name=f'{slot["slot"]:02d}_{commit[:12]}_'+slot['path'].replace('/','__')+('' if complete else '.partial');p=raw/name;assert not p.exists();p.write_bytes(body);overall+=len(body);receipt.update(status=response.status,resolved_url=response.url,headers=dict(response.headers),path=p.as_posix(),bytes=len(body),sha256=sha(p),complete_body=complete)
   if complete:files+=1;success=True
   else:receipt.update(error_type='ResponseSizeLimit',error='cap+1 prefix retained, not complete source')
 except urllib.error.HTTPError as exc:
  body=exc.read(scope['maximum_file_bytes']+1);p=raw/f'{slot["slot"]:02d}_{commit[:12]}_HTTP_error.json';assert not p.exists();p.write_bytes(body);overall+=len(body);receipt.update(status=exc.code,error_type=type(exc).__name__,path=p.as_posix(),bytes=len(body),sha256=sha(p),complete_body=len(body)<=scope['maximum_file_bytes'],error=str(exc))
 except Exception as exc:receipt.update(error_type=type(exc).__name__,error=str(exc))
 receipt.update(seconds=time.perf_counter()-t,code_document_acquired=success);requests.append(receipt);assert overall<=scope['maximum_total_body_bytes'];dump(out,dict(requests=requests,ordinary_requests_total=5+len(requests),code_documents_acquired=files,retained_body_bytes_total=overall,no_external_code_execution_or_native_corpus=True));return success
for slot in reg['selected']:
 success=fetch(slot,slot['primary_commit'],'selected_primary')
 if not success and slot['fallback_commit'] and slot['fallback_commit']!=slot['primary_commit']:failed.append(slot)
for slot in failed:
 if len(requests)>=19 or files>=12:break
 fetch(slot,slot['fallback_commit'],'explicitly_different_immutable_main_after_failed_quoted_slot')
print(dict(code_documents=files,ordinary_requests_total=5+len(requests),retained_body_bytes_total=overall))
