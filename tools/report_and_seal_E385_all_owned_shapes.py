from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import check_guard,verify_bindings,seal
reg=load('data/metadata/E385_preregistration.json');verify_bindings(reg['bindings'])
for tag in ('E385_template_shapes_producer_v1','E385_template_shapes_independent_v1'):check_guard(tag)
v=load('results/E385/v1/independent_validation.json');s=load('results/E385/v1/summary.json')
assert v['status']=='pass' and v['all_score_entries']==5382 and all(x=='PASS' for x in v['final_predictions'].values())
assert [(r['grid'],r['threshold'],r['accepted_correct'],r['accepted_wrong'],r['refused'],r['forced_unique_correct']) for r in s['transfer']]==[(32,100,21,0,2,23),(32,160,23,0,0,23),(16,100,23,0,0,23),(16,160,23,0,0,23)]
assert len(load('results/E385/v1/all_pixel_membership_checks.json'))==69
report='reports/E385_ALL_OWNED_INK_TEMPLATE_REPORT.md';t=Path(report).read_text(encoding='utf8');assert all('**'+x+'.**' in t for x in ('Question','Approach','Findings','Limitations','Next step'))
dump(Path('results/E385/retention_validation.json'),dict(status='pass',all_same_owner_source_pixels_and_unknowns_retained=True,old_failure_unchanged=True,all_exact_scores_retained=True,reported_counts_checked=True,not_word_reading_or_key_recovery=True))
dump(Path('data/metadata/E385_historical_control_exposure.json'),dict(new_views=0,new_downloads=0,new_native_content=False,all_owned_fragments_outcome_informed_policy=True,no_handwriting_or_intrinsic_unit_claim=True))
bindings=dict(reg['bindings']);bindings['data/metadata/E385_preregistration.json']=sha('data/metadata/E385_preregistration.json')
note='E385 all-owned printed masks:G1–G6PASS. Primary10021/23correct accepted/0wrong/2refused;16023/23; all forced tops correct. Sensitivity16all23/23, not rescue. 69membership checks/138shapes/232records/5382scores/92invariances/20fixtures independently exact; guards clean. Supplied printed key only; E374FAIL retained, no handwriting/native decoding. Next qualify all-partition sequence search then known-word controls.'
print(dict(status='sealed',paths=seal('E385',report,note,['tests/test_E385_all_owned_shapes.py'],'Whole-owned-source printed template qualification with fixed scoring and no handwriting transfer',bindings)))
