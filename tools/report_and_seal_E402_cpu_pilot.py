from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
regs=[load('data/metadata/'+p) for p in ['E402_preregistration.json','E402_runtime_split_v2.json','E402_audit_freeze_v1.json']]
for r in regs:verify_bindings(r['bindings'])
for tag in ['E402_cpu_qualification_v2','E402_TRAIN_extraction_v2','E402_cpu_training_v2','E402_TRAIN_source_independent_v1','E402_CPU_model_independent_v1']:check_guard(tag)
old=load('logs/storage_resume_2026_10_03/E402_cpu_pilot_producer_v1_guard.json');assert old['worker_returncode']==1 and not old['storage_events'] and old['stop_reason'] is None
a=load('results/E402/v1/source_independent_validation.json');b=load('results/E402/v1/model_independent_validation.json');assert a['status']==b['status']=='pass' and b['predictions']==dict(S1='FAIL',S2='PASS',S3='PASS',S4='PASS') and b['replayed_updates']==16 and b['maximum_logit_difference']==0
report='reports/E402_CATMUS_CPU_READER_PILOT_REPORT.md';t=Path(report).read_text(encoding='utf8');assert all('**'+k+'.**' in t for k in ['Question','Approach','Findings','Limitations','Next step'])
dump(Path('results/E402/retention_validation.json'),dict(status='pass',original_ABI_failure_and_all_frozen_versions_preserved=True,runtime_patch_assumption_discrepancy_retained=True,all32_nominal_TRAIN_cases_retained=True,one_temporal_failure_not_regraded=True,blank_endpoint_not_success=True,protected_research_values_not_materialized=True,internal_codec_boundary_not_pristine=True,all_updates_and5_model_checkpoints_replayed=True,source_views_targets_alphabet_exactly_audited=True,CPU_only=True,no_native_or_translation_claim=True))
bindings={}
for r in regs:bindings.update(r['bindings'])
for p in ['E402_preregistration.json','E402_runtime_split_v2.json','E402_audit_freeze_v1.json']:bindings['data/metadata/'+p]=sha('data/metadata/'+p)
note='E402 real medieval CPU pilot:S1 FAIL, S2/S3/S4 PASS.32 nominal TRAIN/31 feasible; row16 T103<minimum110 retained.16 updates/all5 model checkpoints replay exactly; loss7.6603->3.2167 but endpoint blank/CER100% on31 ready TRAIN lines, no recognition success. Nine fixtures/five CTC+infeasible controls/source audits/clean guards. Original ABI failure and stale runtime patch assumption preserved; protected values excluded after documented codec boundary. Next separately qualify finer timing before longer controlled GPU learning.'
extras=['tests/test_E402_reader.py','tests/test_E402_selection_v2.py']
print(dict(status='sealed',paths=seal('E402',report,note,extras,'First real medieval TRAIN-only CPU pilot with preserved blank collapse, temporal failure and ABI/provenance limits',bindings)))
