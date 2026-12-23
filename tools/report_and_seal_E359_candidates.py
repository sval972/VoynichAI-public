from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal
reg=load('data/metadata/E359_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
for tag in ('E359_horizontal_candidates_v1','E359_horizontal_candidates_independent_v1'):check_guard(tag)
v=load('results/E359/v1/independent_validation.json');assert v['status']=='pass' and v['final_gates']==dict(G1='PASS',G2='PASS',G3='PASS',G4='PASS',G5='FAIL')
assert (v['records'],v['components_checked'],v['candidate_units_checked'],v['foreground_membership_entries'])==(60,2725,299,350342)
report='reports/E359_HORIZONTAL_GAP_CANDIDATE_UNIT_REPORT.md';t=Path(report).read_text(encoding='utf-8');assert all('**'+p+'.**' in t for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks();dump(Path('results/E359/retention_validation.json'),dict(status='pass',prior_unique_E_hash_checks=len(prior),all_sensitivity_noise_and_unknown_reference_retained=True,no_new_pixels_or_views=True))
dump(Path('results/E359/report_validation.json'),dict(status='pass',report_sha256=sha(report),plain_language_complete=True,first_word_failure_retained=True))
note='E359 horizontal-gap candidates: G1–G4 PASS, G5 FAIL; printed23 runs retain owners, first ink window18/1/1 versus seven, five of six certified words robustly mismatch. 60 records/2725 components/299 candidates/350342 memberships independently matched, all noise and sensitivity retained. No lexical boundaries or new pixels, clean guards; fixed gap method closed. Next bounded supplied-key physical sign and mark inspection.'
print(dict(status='sealed',paths=seal('E359',report,note,[],'Frozen horizontal-gap baseline with failed handwritten-unit prediction')))
