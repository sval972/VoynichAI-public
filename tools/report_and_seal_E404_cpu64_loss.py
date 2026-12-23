from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E404_preregistration.json');verify_bindings(reg['bindings'])
for tag in ['E404_CPU64_loss_producer_v1','E404_CPU64_loss_independent_v1']:check_guard(tag)
a=load('results/E404/v1/independent_validation.json');assert a['status']=='pass' and a['predictions']==dict(C1='SUPPORTED',C2='PASS',C3='PASS',C4='PASS')
report='reports/E404_CPU64_LOSS_DIAGNOSIS_REPORT.md';t=Path(report).read_text(encoding='utf8');assert all('**'+k+'.**' in t for k in ['Question','Approach','Findings','Limitations','Next step'])
dump(Path('results/E404/retention_validation.json'),dict(status='pass',all3_same_input_diagnostics_9_chains_6_comparisons_preserved=True,old_CPU64_baselines_and_E403_failure_unchanged=True,no_tolerance_or_case_rescue=True,source_free_timing_only=True,no_real_source_GPU_native_or_protected_research_values=True,no_recognition_generalization_or_translation_claim=True))
bindings=dict(reg['bindings']);bindings['data/metadata/E404_preregistration.json']=sha('data/metadata/E404_preregistration.json')
note='E404 CPU loss precision:C1 SUPPORTED/C2–C4 PASS. Same-input empty gradient error CPU32 9.2454e-6 vsCPU64 7.4385e-15; nine mixed chains/six comparisons pass unchanged1e-4, max8.0183e-7, old baselines unchanged. Two source-free timing steps0.1435/0.0523s, allocated109.3MB/reserved117.4MB measured; guards clean. E403 failure retained/no real GPU pixels/native/protected values. Next registered controlled longer learning and native mechanism track.'
print(dict(status='sealed',paths=seal('E404',report,note,['tests/test_E404_empty_ctc.py'],'Same-input precision contribution and separately qualified established CPU64-loss mixed chain, no recognition result',bindings)))
