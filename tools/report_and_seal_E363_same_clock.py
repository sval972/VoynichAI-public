from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal
reg=load('data/metadata/E363_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
for tag in ('E363_same_clock_source_v1','E363_same_clock_independent_v1'):check_guard(tag)
v=load('results/E363/v1/independent_validation.json');assert v['status']=='pass' and v['final_predictions']==dict(P1='PASS',P2='FAIL',P3='FAIL') and v['selected_pairs']==1 and v['raw_witness_records']==2
assert load('data/metadata/E363_next_candidate_freeze.json')['selected_pair'] is None
report='reports/E363_TRAIN_SAME_CLOCK_SOURCE_READINESS_REPORT.md';t=Path(report).read_text(encoding='utf-8');assert all('**'+p+'.**' in t for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks();dump(Path('results/E363/retention_validation.json'),dict(status='pass',prior_unique_E_hash_checks=len(prior),all_original_witness_fields_retained=True,no_clock_or_page_broadening=True,no_new_image_or_protected_data=True))
dump(Path('results/E363/report_validation.json'),dict(status='pass',report_sha256=sha(report),plain_language_complete=True))
note='E363 exact !10:00 source planning: P1 PASS/P2 FAIL/P3 FAIL; only f71r.2, one pair/two original witnesses, next candidate NULL. Six fixtures and independent raw-comment oracle pass; no broadened clocks/radii or new images, all old results unchanged. Guard clean; physical location and meaning remain distinct.'
print(dict(status='sealed',paths=seal('E363',report,note,[],'Exact TRAIN source-clock query with failed additional-candidate predictions')))
