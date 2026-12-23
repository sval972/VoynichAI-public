from pathlib import Path
from datetime import datetime, timezone
import sys
sys.path.insert(0, str(Path.cwd()))
from tools.run_positional_inventory import load, dump, sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings, seal
reg = load('data/metadata/LR045_scope_registration.json')
verify_bindings(reg['bindings'])
Path('results/LR045').mkdir(parents=True, exist_ok=True)
report = 'reports/LR045_HISTORICAL_BENCHMARK_READINESS_REPORT.md'
t = Path(report).read_text(encoding='utf8')
assert all('**'+k+'.**' in t for k in ['Question','Approach','Findings','Limitations','Next step'])
summaries = {k: t.split('**'+k+' source summary.** ')[1].split('\n\n')[0] for k in ['Index','Saint Gall']}
assert all(len(s.split()) <= 120 for s in summaries.values())
raw = ['literature/raw/LR045_web_call'+str(i)+'.json' for i in range(1,5)]
assert all(Path(p).is_file() for p in raw)
dump(Path('results/LR045/review.json'), dict(completed_utc=datetime.now(timezone.utc).isoformat(), source_summaries=summaries, summary_words={k:len(v.split()) for k,v in summaries.items()}, quote_words=0, budget_actual=dict(queries=2,opens=3,finds=0,ordinary_requests=0,downloads=0,views=0), raw_bindings={p:sha(p) for p in raw}, source_access=dict(official_full_opens='TIMEOUT',institutional_abstract='HTTP_403',fallback_query_used=True), predictions=dict(D1='PARTIAL_DOCUMENTARY',D2='PARTIAL_DOCUMENTARY',D3='REQUIRES_ACTION',D4='NOT_ESTABLISHED'), no_labels_or_native_features=True, no_signup_contact_or_bypass=True, all_budgets_closed=True))
dump(Path('results/LR045/retention_validation.json'), dict(status='pass',raw_search_and_failed_open_returns_preserved=True,full_source_not_claimed=True,source_terms_not_inferred_from_access=True,no_dataset_or_image_download_or_view=True))
bindings=dict(reg['bindings']);bindings['data/metadata/LR045_scope_registration.json']=sha('data/metadata/LR045_scope_registration.json')
note='LR045 historical benchmark readiness: official search text provides partial provenance and annotation evidence; full pages timeout/abstract HTTP403 retained. D3 REQUIRES_ACTION due to registration, D4 NOT_ESTABLISHED. Two queries/three opens, no data, labels, downloads or views. Next separately registered open historical dataset route.'
extras=raw+['literature/notes/LR045_historical_handwriting_benchmark_readiness_scope.md','tools/refresh_E398_current_strategy.py','logs/E398_strategy_refresh_receipt.json','logs/E398_strategy_session_log.md','logs/project_state_archives/PROJECT_STATE_pre_E398_strategy_refresh.md','logs/project_state_archives/ROADMAP_pre_E398_strategy_refresh.md']
print(dict(status='sealed',summary_words={k:len(v.split()) for k,v in summaries.items()},paths=seal('LR045',report,note,extras,'Bounded primary historical handwriting benchmark readiness, excerpt-only provenance and registration barrier, no acquisition',bindings)))
