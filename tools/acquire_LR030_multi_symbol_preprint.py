from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,urlopen
import sys,time,io
from contextlib import redirect_stderr
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
T=time.perf_counter();reg=load('data/metadata/LR030_scope_registration.json');assert sha(reg['scope'])==reg['scope_sha256'];raw=Path('literature/raw/LR030');assert not raw.exists();raw.mkdir();R=Path('results/LR030');R.mkdir(exist_ok=True)
url='https://arxiv.org/pdf/2608.17096v1'
with urlopen(Request(url,headers={'User-Agent':'VoynichAI research source preservation'}),timeout=90) as response:body=response.read(reg['maximum_document_bytes']+1);status=response.status;resolved=response.url;headers=dict(response.headers.items())
assert status==200 and body.startswith(b'%PDF-') and len(body)<=reg['maximum_document_bytes'] and time.perf_counter()-T<=120
p=raw/'Rozanova_Temerev_arxiv2608_17096v1.pdf';p.write_bytes(body);dump(R/'acquisition_receipt.json',dict(requested_url=url,resolved_url=resolved,status=status,headers=headers,path=p.as_posix(),bytes=len(body),sha256=sha(p),version='2608.17096v1 submitted17August2026',ordinary_public_TLS_verified=True,no_access_bypass=True,retrieved_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-T))
from pypdf import PdfReader
diag=io.StringIO()
with redirect_stderr(diag):reader=PdfReader(io.BytesIO(body));pages=[dict(pdf_page=i+1,text=p.extract_text() or '') for i,p in enumerate(reader.pages)]
(R/'parser_diagnostics.txt').write_text(diag.getvalue(),encoding='utf-8');dump(R/'text_pages.json',pages);dump(R/'extraction_receipt.json',dict(source_sha256=sha(p),text_sha256=sha(R/'text_pages.json'),pages=len(pages),library='pypdf',text_only_no_figures_or_native_code_execution=True,seconds=time.perf_counter()-T));print(dict(status='acquired',bytes=len(body),pages=len(pages)))
