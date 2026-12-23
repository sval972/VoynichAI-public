"""Preserve failed frozen auditor; additive codec spelling repair only."""
from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','input_freeze']:verify_bindings(load('data/metadata/E671_'+n+'.json')['bindings'])
g=load('logs/storage_resume_2026_10_03/E671_INDEPENDENT_LOCAL_INPUT_AUDIT_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason']
assert not Path('results/E671/v1/INPUT/independent_audit.json').exists() and not Path('results/E671/v1/ANALYSIS').exists()
old=Path('tools/verify_E671_input.py').read_text(encoding='utf8');assert old.count("encoding='utf8-sig'")==1
new=Path('tools/verify_E671_input_v2.py');assert not new.exists();new.write_text(old.replace("encoding='utf8-sig'","encoding='utf-8-sig'"),encoding='utf8')
old=Path('tools/run_E671_matrix.py').read_text(encoding='utf8');newworker=Path('tools/run_E671_matrix_v2.py');assert not newworker.exists();assert old.count('E671_INDEPENDENT_LOCAL_INPUT_AUDIT')==1
newworker.write_text(old.replace('E671_INDEPENDENT_LOCAL_INPUT_AUDIT','E671_INDEPENDENT_LOCAL_INPUT_AUDIT_V2'),encoding='utf8')
paths=[new.as_posix(),newworker.as_posix(),'tools/repair_E671_audit_codec_v2.py'];p=Path('data/metadata/E671_additive_repair_v2_freeze.json');assert not p.exists()
dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},failed_original_auditor_preserved=True,reason='Python codec spelling utf8-sig unsupported; utf-8-sig required',before_corrected_audit_and_any_matrix=True,no_method_or_frozen_input_change=True,worker_change_only_guard_receipt_name=True))
