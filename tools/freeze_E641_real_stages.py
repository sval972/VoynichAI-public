from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze']:verify_bindings(load('data/metadata/E641_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='controls_code':
    check_guard('E641_INDEPENDENT_SOURCEFREE_SPARSE_PROOF_AUDIT');assert load('results/E641/v1/QUAL/independent_sparse_proof_qualification_audit.json')['all_complete'];paths=['tools/E641_real_sparse_harness.py','tools/run_E641_controls.py','tools/run_E641_native.py','tools/verify_E641_controls.py','tools/freeze_E641_real_stages.py','results/E641/v1/QUAL/independent_sparse_proof_qualification_audit.json']
elif stage in ['controls_output','native_output']:
    kind='CONTROLS' if stage=='controls_output' else 'NATIVE';tag='E641_FRESH_PROOF_SPARSE_CONTROLS' if kind=='CONTROLS' else 'E641_FRESH_PROOF_SPARSE_NATIVE';check_guard(tag);verify_bindings(load('data/metadata/E641_controls_code_freeze.json')['bindings']);paths=[q.as_posix() for q in (Path('results/E641/v1')/kind).rglob('*') if q.is_file()]
elif stage=='native_readiness':
    check_guard('E641_INDEPENDENT_CONTROL_PROOF_AUDIT');verify_bindings(load('data/metadata/E641_controls_code_freeze.json')['bindings']);verify_bindings(load('data/metadata/E641_controls_output_freeze.json')['bindings']);assert load('results/E641/v1/CONTROLS/independent_control_proof_audit.json')['gate_pass'];paths=['results/E641/v1/CONTROLS/independent_control_proof_audit.json','results/E641/v1/CONTROLS/positive_proofs_AUDIT_DERIVED.json','results/E641/v1/CONTROLS/negative_proofs_audit.json']
else:raise ValueError('Unsupported stage')
p=Path('data/metadata/E641_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),stage=stage,bindings={x:sha(x) for x in paths},before_dependent_stage=True))
