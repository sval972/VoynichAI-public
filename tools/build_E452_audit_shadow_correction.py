from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.research_checkpoint_helpers import registration_commit
p=load('data/metadata/E452_preregistration.json');verify_bindings(p['bindings']);f=load('data/metadata/E452_completed_outputs_binding_v1.json');verify_bindings(f['bindings'])
guard=load('logs/storage_resume_2026_10_03/E452_ELIGIBLE_AUDIT_guard.json');assert guard['worker_returncode']==1 and not guard['stop_reason'] and not guard['storage_events']
original=Path('tools/verify_E452_eligible_registration.py');s=original.read_text(encoding='utf8');old='for i,row in enumerate(records):\n            x,y=row[:2]';assert s.count(old)==1
s=s.replace(old,'for i,candidate_record in enumerate(records):\n            x,y=candidate_record[:2]')
s=s.replace("p=load('data/metadata/E452_preregistration.json');", "verify_bindings(load('data/metadata/E452_audit_correction_v2.json')['bindings']);p=load('data/metadata/E452_preregistration.json');")
v2=Path('tools/verify_E452_eligible_registration_v2.py');assert not v2.exists();v2.write_text(s,encoding='utf8')
note=Path('logs/E452_audit_variable_shadow_correction.md');assert not note.exists();note.write_text('# E452 audit correction, original retained\n\nOriginal independent selection loop reused row, replacing the enclosing metrics dictionary with a NumPy candidate record. Later metrics access stopped with IndexError. Original code, guard/log and all scientific producer outputs preserved unchanged. V2 only renames the inner loop variable; all criteria, calculations, replay and input bindings unchanged. Freeze V2 before rerun; no native trial until completed audit passes. This is a Python auditor defect, not a storage fault or control result.\n',encoding='utf8')
paths=[v2.as_posix(),original.as_posix(),note.as_posix(),'tools/build_E452_audit_shadow_correction.py','data/metadata/E452_completed_outputs_binding_v1.json','logs/storage_resume_2026_10_03/E452_ELIGIBLE_AUDIT_guard.json','logs/storage_resume_2026_10_03/E452_ELIGIBLE_AUDIT.log']
receipt=Path('data/metadata/E452_audit_correction_v2.json');assert not receipt.exists();dump(receipt,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={v:sha(v) for v in paths},producer_and_original_auditor_preserved=True,criteria_unchanged=True,correction='Rename shadowing inner-loop variable only'))
registration_commit('E452_AUDIT_V2',paths+[receipt.as_posix()],'Preserve failed auditor and freeze narrow variable-shadow correction before rerun')
print('E452 corrected auditor V2 frozen; original retained')
