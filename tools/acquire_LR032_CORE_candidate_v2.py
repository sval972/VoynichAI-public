"""One ordinary verified-TLS public request; retain every returned prefix."""
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from datetime import datetime,timezone
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
amend=load('data/metadata/LR032_mirror_amendment_v2.json')
for p,h in amend['bindings'].items():assert sha(p)==h,p
reg=load('data/metadata/LR032_scope_registration.json');assert sha(reg['scope'])==reg['scope_sha256'];T=time.perf_counter();O=Path('literature/raw/LR032');O.mkdir(parents=True,exist_ok=True);receipt=O/'ordinary_request2.json';assert not receipt.exists();target=O/'CORE_Cappelli_reference_candidate.body';assert not target.exists();url='https://files01.core.ac.uk/download/pdf/213385262.pdf';r=dict(request_index=2,requested_url=url,started_utc=datetime.now(timezone.utc).isoformat(),verified_TLS=True,no_retry=True,no_native_access=True,source_candidate_not_edition_verified=True)
try:
 try:response=urlopen(Request(url,headers={'User-Agent':'VoynichAI-research/0.1'}),timeout=120)
 except HTTPError as e:response=e
 with response:
  r.update(status=response.status,headers=dict(response.headers),resolved_url=response.url)
  with target.open('xb') as f:
   remaining=reg['max_document_bytes']+1
   while remaining:
    block=response.read(min(65536,remaining))
    if not block:break
    f.write(block);remaining-=len(block)
  r.update(path=target.as_posix(),bytes=target.stat().st_size,sha256=sha(target),entire_returned_body_within_cap=target.stat().st_size<=reg['max_document_bytes']);r['PDF_header']=target.read_bytes()[:5]==b'%PDF-';r['successful_PDF_candidate']=response.status==200 and r['entire_returned_body_within_cap'] and r['PDF_header'];r['body_not_method_reviewed']=True
except Exception as exc:
 r.update(successful_PDF_candidate=False,error_type=type(exc).__name__,error=str(exc))
 if target.exists():r.update(path=target.as_posix(),bytes=target.stat().st_size,sha256=sha(target),retained_partial_or_unverified_body=True)
r.update(finished_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-T);dump(receipt,r);print({k:r.get(k) for k in ('status','bytes','successful_PDF_candidate','error_type','error')})
