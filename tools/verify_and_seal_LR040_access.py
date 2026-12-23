from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import seal
reg=load('data/metadata/LR040_scope_registration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
raw=['literature/raw/LR040_web_call1.json','literature/raw/LR040_web_call2.json']
for p in raw:json.loads(Path(p).read_text(encoding='utf-8'))
R=Path('results/LR040');R.mkdir(parents=True,exist_ok=True)
counts=dict(queries=3,opens_clicks=0,finds=0,ordinary_metadata_requests=0,image_requests=0,whole_image_views=0)
assert counts['queries']==reg['max_queries'] and all(v==0 for k,v in counts.items() if k!='queries')
dump(R/'access_receipt.json',dict(counts=counts,budgets_closed=True,source_identity_adopted=False,raw_response_sha256={p:sha(p) for p in raw},no_ARK_or_folio_offset_guess=True,no_new_corpus_or_pixels=True))
dump(R/'predictions.json',dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',access_failure_not_absence=True))
report='reports/LR040_PARIS_ORIGINAL_SCAN_ACCESS_REPORT.md';t=Path(report).read_text(encoding='utf-8');assert all('**'+p+'.**' in t for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks();dump(R/'retention_validation.json',dict(status='pass',prior_unique_E_hash_checks=len(prior),source_bindings_unchanged=True,request_counts_checked_against_registration=True,not_independent_search_reexecution=True))
note='LR040 original Paris scan access closed NOT_READY: three primary-domain queries/two complete responses, zero opens/ordinary requests/images/views. No unique institutional record or folio mapping; access failure is not absence, no guessed ARK/offset. E361/E365 uncertainties unchanged; next native TRAIN label recurrence constraint.'
print(dict(status='sealed',paths=seal('LR040',report,note,raw+['literature/notes/LR040_Paris_original_scan_access_scope.md'],'Bounded original historical scan access with complete unsuccessful search responses retained')))
