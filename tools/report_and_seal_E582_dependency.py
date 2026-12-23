from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E582_preregistration.json','data/metadata/E582_selected_wheel.json','data/metadata/E582_provenance_recovery_binding.json','data/metadata/E582_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for t in ['E582_PINNED_PACKAGE_METADATA','E582_LOCAL_PINNED_Z3_PROVENANCE_RECOVERY','E582_INDEPENDENT_LOCAL_DEPENDENCY_AUDIT']:check_guard(t)
a=load('results/E582/v1/independent_dependency_audit.json');assert all(a[k] for k in ['P1','P2','P3']);dump(Path('results/E582/retention_validation.json'),dict(status='pass_pinned_project_local_dependency',version=a['version'],wheel_sha256=a['wheel_sha256'],payload_files=a['verified_original_payload_files'],installed_files=a['installed_files_rehashed'],resource_limit_unknown_preserved=True,no_corpus_use=True))
extras=['research/notes/E582_Z3_FEASIBILITY_PLAN.md','literature/raw/E582_z3_primary_search_representation.json','literature/raw/E582_z3_primary_open_representations.json','literature/raw/E582_z3_package/z3_solver_5_1_0_0_pypi.json']
print(seal('E582','reports/E582_PINNED_LOCAL_Z3_DEPENDENCY_REPORT.md','E582 pinned local Z3 dependency verified: published wheel hash, 39 payload/43 installed files, OS-resolved local DLL, controlled outcomes and resource UNKNOWN. No corpus use; finite SMT qualification next.',extras,'Project-local independent solver provenance and controlled smoke only; no decipherment evidence',bindings))
