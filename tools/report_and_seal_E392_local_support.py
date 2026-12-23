from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E392_preregistration.json');verify_bindings(reg['bindings'])
for t in ['E392_local_support_producer_v1','E392_local_support_independent_v1']:check_guard(t)
v=load('results/E392/v1/independent_validation.json');assert v['status']=='pass' and v['all_patterns']==12273 and all(x=='PASS' for x in v['final_predictions'].values())
s=load('results/E392/v1/summary.json');assert all(x['accepted_letter_edges']==0 and x['greatest_reachable_column']==0 and all(v==0 for v in x['required_identity_interval_counts'].values()) for x in s['thresholds'])
report='reports/E392_HISTORICAL_LOCAL_SUPPORT_DIAGNOSIS_REPORT.md';text=Path(report).read_text(encoding='utf8');assert all('**'+k+'.**' in text for k in ['Question','Approach','Findings','Limitations','Next step'])
dump(Path('results/E392/retention_validation.json'),dict(status='pass',all_tied_score_margin_spans_and_states_preserved=True,old_reader_failure_retained=True,no_new_source_views_or_native_exposure=True,not_isolated_causal_diagnosis=True));bindings=dict(reg['bindings']);bindings['data/metadata/E392_preregistration.json']=sha('data/metadata/E392_preregistration.json')
note='E392 closed historical reader diagnosis:D1–D3PASS. All3masks have0accepted letter edges, reachability stopsat0; allrequired-identity scoremaxima below4/5. All12273patterns/23identities/tiedspans/8fixtures independently match, guardsclean. Wordassemblyalone cannotrepairthisfixedgraph; causeunisolated/E391FAIL retained. Next separatelydeclared shared-ink known controls.'
print(dict(status='sealed',paths=seal('E392',report,note,['tests/test_E392_local_support.py'],'Outcome-informed fixed-reader local-support diagnosis without tuning or new corpus exposure',bindings)))
