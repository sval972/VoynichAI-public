from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now,read
assert not(R/'logs/resume_20261019_checkpoint_164.json').exists()
assert not(R/'logs/project_state_archives/PROJECT_STATE_pre_resume_checkpoint164_20261019.md').exists()
guard='logs/storage_resume_2026_10_03/OP_E948_actual_v1_guard.json';assert read(guard)['worker_returncode']==0
old='tools/checkpoint_selected_scopes_target1_v14_stream.py';s=(R/old).read_text()
needle="'OP_E917_closure_v1' if scope=='E917' else 'OP_'+scope+'_final_v1'"
replacement="'OP_E917_closure_v1' if scope=='E917' else 'OP_E948_actual_v1' if scope=='E948' else 'OP_'+scope+'_final_v1'"
assert s.count(needle)==1;s=s.replace(needle,replacement,1);ast.parse(s)
(R/'tools/checkpoint_selected_scopes_target1_v15_stream.py').open('xb').write(s.encode())
s=(R/'tools/checkpoint_next_closed_scope_OP_v1.py').read_text().replace('checkpoint_selected_scopes_target1_v14_stream','checkpoint_selected_scopes_target1_v15_stream')
s=s.replace("s=old.decode()","s=old.decode().replace('helper v14 keeps','helper v15 keeps',1)")
ast.parse(s);(R/'tools/checkpoint_next_closed_scope_OP_v2.py').open('xb').write(s.encode())
write('data/metadata/checkpoint164_guard_alias_failure_note.json',dict(utc=now(),failed_operational_command='tools/checkpoint_next_closed_scope_OP_v1.py E948 164 41',failure='FileNotFoundError for OP_E948_final_v1_guard.json; scope registered and executed under OP_E948_actual_v1',checkpoint164_and_state_archive_absent_after_failed_attempt=True,old_helper_path=old,old_helper_SHA256=sha(old),new_helper='tools/checkpoint_selected_scopes_target1_v15_stream.py',new_helper_SHA256=sha('tools/checkpoint_selected_scopes_target1_v15_stream.py'),only_new_scope_guard_alias_changed=True,recorded_actual_guard=guard,recorded_actual_guard_SHA256=sha(guard),no_fabricated_guard_or_actual_rerun=True,not_new_experiment_P0_partial=True))
print('Preserved checkpoint-only guard-name failure; v15 recognizes real E948 actual guard, old helper unchanged.')
