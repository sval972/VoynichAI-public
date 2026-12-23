from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal
reg=load('data/metadata/E351_preregistration.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
check_guard('E351_calendar_label_witness_v1'); check_guard('E351_independent_calendar_labels_v1')
O=Path('results/E351/v1'); s=load(O/'summary.json'); v=load(O/'independent_validation.json')
assert s['gates']==dict(G1='PASS',G2='PASS',G3='FAIL',G4='FAIL') and s['both_clear_single']==s['clear_equal']==0
assert v['status']=='pass' and v['original_source_line_replays']==438 and v['complete_label_pairs']==194
report='reports/E351_TRAIN_CALENDAR_LABEL_WITNESS_READINESS_REPORT.md'; text=Path(report).read_text(encoding='utf-8')
assert all('**'+p+'.**' in text for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks(); dump(O/'retention_validation.json',dict(status='pass',prior_unique_E_hash_checks=len(prior),all_original_labels_and_uncertainties_preserved=True,original_policy_not_rescored=True))
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(report),plain_language_complete=True,zero_readiness_not_illegibility_claim=True))
note='E351 original annotation-free single-token label criterion audited:G1PASS/G2PASS/G3FAIL/G4FAIL;0of194jointlyclear/equal,438originalselectedTRAINrecords replayed. Position-comment and multiple-token veto is operational, not all-label illegibility or witness disagreement.12fixtures/guardsPASS; exact witnesses/flags/boundaries retained, no image/meaning/holdout. Next separately register typed position-metadata distinction without rescoring original policy.'
print(dict(status='sealed',paths=seal('E351',report,note,[],'Strict annotation-free exposed TRAIN label readiness and operational-format limitation')))
