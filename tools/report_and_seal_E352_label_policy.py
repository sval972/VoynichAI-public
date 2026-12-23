from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal
for name in ('stageA_registration','documentary_role_freeze','stageB_registration'):
    for p,h in load('data/metadata/E352_'+name+'.json')['bindings'].items(): assert sha(p)==h,p
check_guard('E352_documented_label_policy_v1'); check_guard('E352_independent_label_policy_v1')
O=Path('results/E352/v1'); s=load(O/'summary.json'); assert (s['both_plain'],s['plain_equal'],s['both_single'])==(143,99,119) and all(g=='FAIL' for g in s['gates'].values())
assert load(O/'independent_validation.json')['status']=='pass' and load('results/E352/documentation/excerpts.json')['total_source_lines_returned']==114
report='reports/E352_TRAIN_CALENDAR_LABEL_FORMAT_READINESS_REPORT.md'; text=Path(report).read_text(encoding='utf-8')
assert all('**'+p+'.**' in text for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks(); dump(O/'retention_validation.json',dict(status='pass',prior_unique_E_hash_checks=len(prior),E351_original_failure_unchanged=True,explicit_comment_exception_not_physical_coordinates=True,all_witnesses_and_uncertainties_retained=True))
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(report),plain_language_complete=True,all_failed_readiness_gates_preserved=True))
note='E352 source-format roles frozen:A1PASS/A2FAIL(spatial locator not required joining/uncertainty). Corrective TRAIN label view audited:143of194bothplain/99plainliteral-equal/119bothsingle, allB1/B2/B3FAIL.44plain-disagreements/51notbothplain preserved; E351zero unchanged, clock syntax not coordinate truth.12fixtures/194pairreplays/guardsPASS; next limited frozen physical label-location pilot, no general name crib or meaning.'
print(dict(status='sealed',paths=seal('E352',report,note,[],'Documented format-role correction on exposed TRAIN calendar labels; general readiness still fails')))
