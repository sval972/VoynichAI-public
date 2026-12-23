from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','controls_code_freeze','controls_output_freeze','native_readiness_freeze','native_output_freeze']:verify_bindings(load('data/metadata/E641_'+n+'.json')['bindings'])
check_guard('E641_FRESH_PROOF_SPARSE_NATIVE');paths=['tools/derive_E641_native_proof_audit.py','tools/verify_E641_native_proofs.py','tools/freeze_E641_native_audit.py','tools/verify_E639_native_sparse.py','data/metadata/E641_native_audit_derivation_receipt.json'];p=Path('data/metadata/E641_native_audit_method_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_native_proof_audit=True,no_negative_search=True))
