"""Retain failed v1 and its byte archive; normalize only the new mutable state."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
code=(R/'tools/update_state_after_E785.py').read_text(encoding='utf8')
replacements={
"old=before.decode('utf8')":"old=before.decode('utf8').replace('\\r\\n','\\n');old=old.replace('**60%remaining/40%used**','**59%remaining/41%used**')",
"with (R/archive).open('xb') as f:f.write(before)":"assert (R/archive).read_bytes()==before, 'v1 must not have changed live state'",
"latest60%remaining":"latest59%remaining",
"logs/E785_state_milestone_update.json":"logs/E785_state_milestone_update_v2.json",
"goal_active=True)":"goal_active=True,state_update_v1_failed_before_live_mutation=True,line_endings_normalized_in_new_live_file=True)"
}
for old,new in replacements.items():assert code.count(old)==1,(old,code.count(old));code=code.replace(old,new)
exec(compile(code,str(Path(__file__).resolve()),'exec'))
