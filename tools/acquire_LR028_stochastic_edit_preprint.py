from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,urlopen
from hashlib import sha256
from contextlib import redirect_stderr
import sys,io,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
T=time.perf_counter();reg=load('data/metadata/LR028_preregistration.json');assert sha(reg['scope'])==reg['scope_sha256']
R=Path('literature/raw/LR028');assert not R.exists();R.mkdir(parents=True)
url='https://arxiv.org/pdf/cmp-lg/9610005v3'
with urlopen(Request(url,headers={'User-Agent':'VoynichAI research source preservation'}),timeout=45) as response:
 raw=response.read(10*2**20+1);status=response.status;resolved=response.url;headers=dict(response.headers.items())
assert status==200 and raw.startswith(b'%PDF-') and len(raw)<=10*2**20
path=R/'Ristad_Yianilos_cmp-lg_9610005v3.pdf';path.write_bytes(raw)
dump(R/'acquisition_receipt_v1.json',dict(requested_url=url,resolved_url=resolved,status=status,headers=headers,path=path.as_posix(),bytes=len(raw),sha256=sha(path),retrieved_utc=datetime.now(timezone.utc).isoformat(),version='cmp-lg/9610005v3, 2 November1997',no_access_control_bypass=True,seconds=time.perf_counter()-T))
from pypdf import PdfReader
diagnostics=io.StringIO()
with redirect_stderr(diagnostics):
 reader=PdfReader(io.BytesIO(raw));pages=[dict(pdf_page=i+1,text=p.extract_text() or '') for i,p in enumerate(reader.pages)]
(R/'parser_diagnostics_v1.txt').write_text(diagnostics.getvalue(),encoding='utf-8');dump(R/'text_pages_v1.json',pages)
assert len(pages)==31 and 'Ristad' in pages[0]['text'] and '1997' in pages[0]['text']
dump(R/'extraction_receipt_v1.json',dict(source_sha256=sha(path),text_sha256=sha(R/'text_pages_v1.json'),pages=len(pages),library='pypdf',text_only_no_figures=True,seconds=time.perf_counter()-T))
print(dict(status='acquired',bytes=len(raw),pages=len(pages)))
