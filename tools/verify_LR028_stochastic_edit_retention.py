from pathlib import Path
from hashlib import sha256
import json,io,sys,time
from contextlib import redirect_stderr
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers import check_guard
from pypdf import PdfReader
T=time.perf_counter();reg=load('data/metadata/LR028_preregistration.json');assert sha(reg['scope'])==reg['scope_sha256']
for p,h in reg['prior_bindings'].items():assert sha(p)==h,p
check_guard('LR028_stochastic_edit_acquisition_v1');R=Path('literature/raw/LR028');receipt=load(R/'acquisition_receipt_v1.json');raw=Path(receipt['path']).read_bytes();assert raw.startswith(b'%PDF-') and len(raw)==receipt['bytes']==281997 and sha256(raw).hexdigest()==receipt['sha256']
diag=io.StringIO()
with redirect_stderr(diag):reader=PdfReader(io.BytesIO(raw));pages=[dict(pdf_page=i+1,text=p.extract_text() or '') for i,p in enumerate(reader.pages)]
assert pages==load(R/'text_pages_v1.json') and len(pages)==31
assert '9610005v3' in pages[0]['text'] and '1997' in pages[0]['text'] and 'Ristad' in pages[0]['text']
for page,needle in ((3,'String Distance'),(6,'2.3 Estimation'),(8,'expectation-step'),(9,'Parameter Tying'),(27,'B.1 Parameterization'),(29,'conditioned on the string lengths')):assert needle in pages[page-1]['text'],(page,needle)
(R/'parser_diagnostics_roundtrip_v1.txt').write_text(diag.getvalue(),encoding='utf-8')
calls=[load(f'literature/raw/LR028_web_call{i}.json') for i in (1,2,3)];queries=sum(len(c['args'].get('search_query',[])) for c in calls);opens=sum(len(c['args'].get('open',[])) for c in calls);assert queries==1 and opens==4
prior=prior_checks();out=Path('results/LR028');assert not out.exists();out.mkdir()
dump(out/'retention_validation.json',dict(status='pass',queries=queries,web_retrievals=opens,finds=0,ordinary_downloads=1,PDF_bytes=len(raw),PDF_sha256=sha256(raw).hexdigest(),PDF_pages=len(pages),text_extraction_roundtrip_exact=True,shared_pypdf_not_independent_extraction_engine=True,read_method_PDF_pages=[3,4,5,6,7,8,9,27,28,29,30,31],title_page_metadata_read=True,full_paper_results_or_figures_not_reviewed=True,no_external_estimator_replication=True,no_native_or_estimator_change=True,scope_sha256=sha(reg['scope']),prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-T))
print(dict(status='pass',pages=31,queries=queries,opens=opens))
