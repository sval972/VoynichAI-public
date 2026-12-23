from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal
reg=load('data/metadata/E358_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
for tag in ('E358_window_ownership_v1','E358_window_ownership_independent_v1'):check_guard(tag)
v=load('results/E358/v1/independent_validation.json');assert v['status']=='pass' and v['final_gates']==dict(G1='PASS',G2='PASS',G3='PASS',G4='PASS')
assert (v['components_compared'],v['local_parent_links_compared'],v['foreground_membership_entries_compared'])==(357,369,70408)
report='reports/E358_PRINTED_KEY_BOUNDARY_OWNERSHIP_REPORT.md';t=Path(report).read_text(encoding='utf-8');assert all('**'+p+'.**' in t for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks();dump(Path('results/E358/retention_validation.json'),dict(status='pass',prior_unique_E_hash_checks=len(prior),all_raw_membership_and_old_results_retained=True,no_new_view_or_native_data=True))
dump(Path('results/E358/report_validation.json'),dict(status='pass',report_sha256=sha(report),plain_language_complete=True,producer_pending_G2_preserved=True))
note='E358 whole-band printed-key ownership: final G1–G4 PASS; six primary q/y edge pieces belong to r/z, all three primary masks have 23 components and one owner per cell. Sensitivity 100/c4 splits c; 357 components, 369 parent links, 70408 memberships independently matched. E357 unchanged; no new views/native data, guards clean. Next frozen horizontal-gap candidate-unit baseline without lexical fitting.'
print(dict(status='sealed',paths=seal('E358',report,note,[],'Whole-band ownership diagnostic with all boundary and sensitivity outcomes retained')))
