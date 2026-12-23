from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
assert not(R/'logs/resume_20261019_checkpoint_303.json').exists();s=(R/'tools/checkpoint_selected_scopes_target1_v46_stream.py').read_text()
anchor="  for tag in [('OP_E1086_partial_closure_v1' if scope=='E1086'";assert s.count(anchor)==1
addition="  if scope=='E1090':\n   from tools.E1090_checkpoint_final_adapter import validate_final\n   assert validate_final(read('logs/storage_resume_2026_10_03/OP_E1090_run_v1_guard.json'),a)\n"
s=s.replace(anchor,addition+"  for tag in [('OP_E1090_run_v1' if scope=='E1090' else 'OP_E1086_partial_closure_v1' if scope=='E1086'");(R/'tools/checkpoint_selected_scopes_target1_v48_stream.py').open('x',encoding='utf8',newline='\n').write(s)
s=(R/'tools/checkpoint_selected_scopes_target1_v47_stream.py').read_text().replace('checkpoint_selected_scopes_target1_v46_stream','checkpoint_selected_scopes_target1_v48_stream');(R/'tools/checkpoint_selected_scopes_target1_v49_stream.py').open('x',encoding='utf8',newline='\n').write(s)
s=(R/'tools/checkpoint_next_closed_scope_OP_v29.py').read_text().replace('checkpoint_selected_scopes_target1_v47_stream','checkpoint_selected_scopes_target1_v49_stream').replace('E1090_checkpoint_bridge_qualification.json','E1090_checkpoint_bridge_qualification_v2.json').replace('OP_E1090_checkpoint_bridge_qualification_v1','OP_E1090_checkpoint_bridge_qualification_v2');(R/'tools/checkpoint_next_closed_scope_OP_v30.py').open('x',encoding='utf8',newline='\n').write(s)
s=(R/'tools/checkpoint_E1090_v2_OP.py').read_text().replace('checkpoint_next_closed_scope_OP_v29','checkpoint_next_closed_scope_OP_v30');(R/'tools/checkpoint_E1090_v3_OP.py').open('x',encoding='utf8',newline='\n').write(s)
write('data/metadata/E1090_checkpoint_schema_incident_v2.json',dict(utc=now(),failed_guard='OP_E1090_checkpoint303_v2',error='Missing default OP_E1090_final_v1 guard; registered controller actually completed as OP_E1090_run_v1',default_guard_never_created=True,no_checkpoint303_or_state_write=True,scientific_reruns=0,new_original_P0_partial=False,actual_controller_guard='OP_E1090_run_v1',actual_controller_script='tools/run_E1090_OP.py',all_old_helpers_unchanged=True));print('E1090 additive actual-controller tag adapter prepared; no fake default guard or result rerun.')
