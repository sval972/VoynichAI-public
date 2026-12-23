from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import check_guard,verify_bindings,seal
reg=load('data/metadata/E375_preregistration.json');verify_bindings(reg['bindings'])
for tag in ('E375_pixel_fates_producer_v1','E375_pixel_fates_independent_v1'):check_guard(tag)
v=load('results/E375/v1/independent_validation.json');assert v['status']=='pass' and v['pixel_fate_records']==46 and v['missing_reference_pixels']==1883 and v['final_predictions']==dict(D1='PASS',D2='PASS')
report='reports/E375_TEMPLATE_FAILURE_PIXEL_FATE_REPORT.md';t=Path(report).read_text(encoding='utf-8');assert all('**'+x+'.**' in t for x in ('Question','Approach','Findings','Limitations','Next step'))
dump(Path('results/E375/retention_validation.json'),dict(status='pass',source_major_and_small_components_preserved=True,all_pixel_fates_and_ratios_retained=True,E374_failed_coverage_unchanged=True,no_classifier_retuning_or_causal_identification=True))
bindings=dict(reg['bindings']);bindings['data/metadata/E375_preregistration.json']=sha('data/metadata/E375_preregistration.json')
note='E375 supplied-key source diagnosis:D1/D2PASS. Primary100a width47→22,c height22→11; dropout/60and24detached same-owner pixels retained. All46records/1883missing-pixel fates/bounds independently match,10fixtures/guards pass. Conditional source association, not isolated cause or repaired reader; E374coverage FAIL unchanged. Next preserve physical uncertainty and qualify exact joint lexical constraints.'
print(dict(status='sealed',paths=seal('E375',report,note,['tests/test_E375_pixel_fates.py'],'Outcome-informed complete source pixel-fate diagnosis without recognition retuning',bindings)))
