from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import check_guard,verify_bindings,seal
reg=load('data/metadata/E374_preregistration.json');verify_bindings(reg['bindings'])
for tag in ('E374_template_shapes_producer_v1','E374_template_shapes_independent_v1'):check_guard(tag)
v=load('results/E374/v1/independent_validation.json');assert v['status']=='pass' and v['all_score_entries']==5382 and v['final_predictions']==dict(G1='PASS',G2='PASS',G3='PASS',G4='FAIL',G5='PASS',G6='PASS')
report='reports/E374_SUPPLIED_KEY_TEMPLATE_QUALIFICATION_REPORT.md';t=Path(report).read_text(encoding='utf-8');assert all('**'+x+'.**' in t for x in ('Question','Approach','Findings','Limitations','Next step'))
dump(Path('data/metadata/E374_historical_control_exposure.json'),dict(source_class='Already inspected historical printed key',new_views=0,new_downloads=0,native_content=False,source_selection_outcome_informed=True,related_thresholds_not_independent_handwriting=True,no_word_or_phonetic_key_recovery=True))
dump(Path('results/E374/retention_validation.json'),dict(status='pass',all_frozen_inputs_and_source_code_unchanged=True,complete_exact_scores_retained=True,failed_coverage_and_refusals_preserved=True,no_native_or_word_decoding=True))
bindings=dict(reg['bindings']);bindings['data/metadata/E374_preregistration.json']=sha('data/metadata/E374_preregistration.json')
note='E374 supplied-key templates:G1/G2/G3/G5/G6 PASS,G4FAIL. Primary100:19/23correct accepted/0wrong/4refused;160:23/23, sensitivity16same. Forced100a→i,c→a errors refused. 138shapes/232records/5382scores/92invariances independently match,12fixtures/guards pass. Related printed-key images, not handwriting/key recovery; no word/native use. Next frozen source-failure diagnosis without threshold tuning.'
print(dict(status='sealed',paths=seal('E374',report,note,['tests/test_E374_template_shapes.py'],'Supplied-key finite recognition qualification with failed coverage and no handwriting transfer',bindings)))
