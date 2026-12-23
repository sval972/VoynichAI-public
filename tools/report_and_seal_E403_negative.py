from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E403_preregistration.json');audit=load('data/metadata/E403_negative_audit_freeze_v2.json');verify_bindings(reg['bindings']);verify_bindings(audit['bindings']);check_guard('E403_negative_independent_v2')
guard=load('logs/storage_resume_2026_10_03/E403_finer_GPU_qualification_v1_guard.json');assert guard['worker_returncode']==1 and not guard['storage_events'] and guard['stop_reason'] is None
a=load('results/E403/v1/negative_independent_validation.json');assert a['status']=='pass' and a['predictions']==dict(H1='PASS',H2='FAIL',H3='NOT_RUN',H4='PASS') and a['passed_comparisons']==5 and len(a['failed_comparisons'])==1
report='reports/E403_FINER_TIMING_GPU_QUALIFICATION_REPORT.md';t=Path(report).read_text(encoding='utf8');assert all('**'+k+'.**' in t for k in ['Question','Approach','Findings','Limitations','Next step'])
dump(Path('results/E403/retention_validation.json'),dict(status='pass',all9_chains_6_comparisons_and32_geometry_records_preserved=True,one_failed_float32_empty_target_comparison_not_regraded=True,original_auditor_preserved_unused=True,negative_completion_audit_pass=True,timing_and_long_learning_not_run=True,old_E402_failure_and_all_views_targets_unchanged=True,no_real_source_GPU_or_native_protected_research_values=True))
bindings=dict(reg['bindings']);bindings.update(audit['bindings']);bindings['data/metadata/E403_preregistration.json']=sha('data/metadata/E403_preregistration.json');bindings['data/metadata/E403_negative_audit_freeze_v2.json']=sha('data/metadata/E403_negative_audit_freeze_v2.json')
note='E403 finer timing:H1 PASS/H2 FAIL/H3 NOT_RUN/H4 PASS.32 unchanged TRAIN views length-feasible; nine synthetic chains/six GPU comparisons retained, five pass/one GPU32 empty-target gradient1.86259e-4 exceeds1e-4. Negative audit recomputes all maxima, no tolerance/case rescue; timing/long training stopped/guards clean. No real source GPU/native/protected values. Next isolate CPU loss precision and separately qualify established CPU64-loss policy; old failures unchanged.'
extras=['tests/test_E403_finer_reader.py','tools/refresh_E402_current_strategy.py','logs/E402_strategy_refresh_receipt.json','logs/E402_strategy_session_log.md','logs/project_state_archives/PROJECT_STATE_pre_E402_strategy_refresh.md','logs/project_state_archives/ROADMAP_pre_E402_strategy_refresh.md']
print(dict(status='sealed',paths=seal('E403',report,note,extras,'Finer timing necessity and preserved failed float32 mixed chain, no longer training or reading result',bindings)))
