from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E612_preregistration.json','data/metadata/E612_output_freeze.json','data/metadata/E612_encoding_audit_amendment_v2.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for tag in ['E612_INTERNAL_V011_BUILD','E612_INDEPENDENT_INTERNAL_V011_AUDIT_V2']:check_guard(tag)
failed=load('logs/storage_resume_2026_10_03/E612_INDEPENDENT_INTERNAL_V011_AUDIT_guard.json');assert failed['worker_returncode']==1 and not failed['storage_events'] and not failed['stop_reason'];a=load('results/E612/v1/independent_internal_v011_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']) and a['new_claims']==a['numeric_displays']==26 and a['inherited_claims']==1039;dump(Path('results/E612/retention_validation.json'),dict(status='pass_internal_methods_v011',inherited_claims=1039,new_claims=26,published=False,external_review=False,native_decipherment=False,new_experiment=False));print(seal('E612','reports/E612_INTERNAL_METHODS_V011_REPORT.md','E612internalv0.11adds26source-bound claims with1039inherited definitions unchanged; exact editorial audit passes, codec-alias failure preserved. Unsubmitted/unpublished, no new native result.',['papers/templates/E612_v011_template.md']+[s.as_posix() for s in Path('papers/component_cipher_controls/v0.11').rglob('*') if s.is_file()],'Retrospective internal methods synthesis only; no external review, novelty, publication or decipherment claim',bindings))
