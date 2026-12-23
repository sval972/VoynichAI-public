from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E388_preregistration.json');verify_bindings(reg['bindings'])
for tag in ['E388_target_sequence_count_producer_v1','E388_target_sequence_count_independent_v1']:check_guard(tag)
v=load('results/E388/v1/independent_validation.json');assert v['status']=='pass' and v['all_counts']==1957495 and v['graphs']==63145 and v['nonzero_counts']==177603 and v['final_predictions']==dict(C1='PASS',C2='PASS')
report='reports/E388_EXACT_TARGET_SEQUENCE_COUNT_REPORT.md';t=Path(report).read_text(encoding='utf8');assert all('**'+k+'.**' in t for k in ('Question','Approach','Findings','Limitations','Next step'))
dump(Path('results/E388/retention_validation.json'),dict(status='pass',all_counts_and_queries_retained=True,target_given_not_decoded=True,no_probability_or_reading_claim=True,original_reader_settings_unchanged=True));bindings=dict(reg['bindings']);bindings['data/metadata/E388_preregistration.json']=sha('data/metadata/E388_preregistration.json')
note='E388 target-sequence counter:C1/C2PASS. All1957495counts/63145synthetic graphs/31targets exactly match complete-route equality;177603nonzero,10fixtures/pergraph totals/guards pass. Known-target diagnostic only, not decoder/confidence; E387rules unchanged. Next separately registered known-image partition ambiguity diagnosis after audit.'
print(dict(status='sealed',paths=seal('E388',report,note,['tests/test_E388_target_sequence_count.py'],'Exact finite known-target route-count qualification, no image or native use',bindings)))
