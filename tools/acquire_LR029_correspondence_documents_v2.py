"""Standard-library fallback; v1 failed before any HTTP request (requests absent)."""
from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,urlopen
from urllib.error import HTTPError
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/LR029_scope_registration.json');assert sha(reg['scope'])==reg['scope_sha256'];R=Path('results/LR029');R.mkdir(exist_ok=True);raw=Path('literature/raw/LR029');assert not raw.exists();raw.mkdir()
old=load('logs/storage_resume_2026_10_03/LR029_correspondence_documents_v1_guard.json');assert old['worker_returncode']==1 and not old['storage_events'] and not old['stop_reason'];assert "ModuleNotFoundError: No module named 'requests'" in Path('logs/storage_resume_2026_10_03/LR029_correspondence_documents_v1.log').read_text(encoding='utf-8')
jobs=(('Yale_MS408A_finding_aid','https://ead-pdfs.library.yale.edu/13090.pdf','Yale_MS408A_finding_aid.pdf'),('Neal_Baresch_editorial_English','https://philipneal.net/voynichsources/barschius_1637_english/','Neal_Baresch_editorial_English.html'));receipts=[]
for label,url,filename in jobs:
 T=time.perf_counter();receipt=dict(label=label,requested_url=url,started_utc=datetime.now(timezone.utc).isoformat(),ordinary_public_request=True,TLS_verification=True,no_auth_or_bypass=True)
 try:
  try:response=urlopen(Request(url,headers={'User-Agent':'VoynichAI research source preservation'}),timeout=90)
  except HTTPError as exc:response=exc
  with response:
   receipt.update(status_code=response.status,resolved_url=response.url,content_type=response.headers.get('Content-Type'),headers={k:response.headers.get(k) for k in ('Date','Last-Modified','ETag')});chunks=[];size=0
   while True:
    chunk=response.read(65536)
    if not chunk:break
    size+=len(chunk)
    if size>reg['maximum_document_bytes'] or time.perf_counter()-T>reg['maximum_download_seconds']:raise RuntimeError('registered source size/time cap')
    chunks.append(chunk)
  body=b''.join(chunks);out=raw/(filename if receipt['status_code']==200 else filename+'.failed_response.bin');out.write_bytes(body);receipt.update(bytes=len(body),path=out.as_posix(),sha256=sha(out),public_document_acquired=receipt['status_code']==200)
  if label=='Yale_MS408A_finding_aid' and receipt['status_code']==200:
   assert body.startswith(b'%PDF');from pypdf import PdfReader
   pages=[dict(page=i+1,text=p.extract_text()) for i,p in enumerate(PdfReader(out).pages)];dump(R/'Yale_finding_aid_text_pages.json',pages);receipt['extracted_pages']=len(pages);receipt['text_only_no_visual_layout_review']=True
 except Exception as exc:receipt.update(public_document_acquired=False,error_type=type(exc).__name__,error=str(exc))
 receipt.update(seconds=time.perf_counter()-T,finished_utc=datetime.now(timezone.utc).isoformat());receipts.append(receipt);dump(R/'source_acquisition_receipts.json',dict(attempted_requests=len(receipts),maximum_requests=2,earlier_v1_failed_before_HTTP_no_request_budget_spent=True,receipts=receipts));print(dict(label=label,status=receipt.get('status_code'),acquired=receipt['public_document_acquired'],error=receipt.get('error_type')),flush=True)
assert len(receipts)==2
