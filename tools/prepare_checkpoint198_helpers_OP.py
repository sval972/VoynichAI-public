from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
source='tools/checkpoint_selected_scopes_target1_v25_stream.py';s=(R/source).read_bytes().decode()
needle=" for f in ([] if scope=='E978' else read('data/metadata/E933_pre_source_gate_stop.json' if scope=='E933' else 'data/metadata/E870_inventory_code_freeze.json' if scope=='E870' else f'data/metadata/{scope}_code_freeze.json')['runtime_files']):"
assert needle in s;s=s.replace(needle,' for f in selected_runtime_records(scope):')
at=s.index('\ndef run(')
helper='''
def selected_runtime_records(scope):
 if scope=='E978':return []
 path='data/metadata/E933_pre_source_gate_stop.json'if scope=='E933'else'data/metadata/E870_inventory_code_freeze.json'if scope=='E870'else f'data/metadata/{scope}_code_freeze.json'
 frozen=read(path)
 if scope=='E982':
  from tools.E982_runtime import snapshot
  assert snapshot()==frozen['selected_runtime_snapshot']
  return frozen['selected_runtime_snapshot']['selected_files']
 return frozen['runtime_files']
'''
s=s[:at]+helper+s[at:];s=s.replace("f'\\n19Oct: Checkpoint","f'\\n{datetime.now(timezone.utc).date().isoformat()} UTC: Checkpoint")
ast.parse(s);target='tools/checkpoint_selected_scopes_target1_v26_stream.py';(R/target).open('xb').write(s.encode())
old='tools/checkpoint_next_closed_scope_OP_v12.py';s=(R/old).read_bytes().decode().replace('checkpoint_selected_scopes_target1_v25_stream','checkpoint_selected_scopes_target1_v26_stream')
needle="s=re.sub(r'Latest observed\\d+%remaining/\\d+%used',f'Latest observed{remaining}%remaining/{100-remaining}%used',s,count=1)"
assert needle in s;s=s.replace(needle,needle+"\ns,n=re.subn(r'Latest\\s+observed\\s+\\*\\*\\d+% remaining / \\d+% used\\*\\*',f'Latest\\nobserved **{remaining}% remaining / {100-remaining}% used**',s,count=1);assert n==1\ns=s.replace('helperv25','helperv26',1)")
ast.parse(s);out='tools/checkpoint_next_closed_scope_OP_v13.py';(R/out).open('xb').write(s.encode())
write('data/metadata/checkpoint198_helper_preparation.json',dict(utc=now(),old_core_SHA256=sha(source),old_wrapper_SHA256=sha(old),new_core_SHA256=sha(target),new_wrapper_SHA256=sha(out),only_new_E982_selected_runtime_identity_schema_added=True,all_old_partial_and_LFS_checks_preserved=True,pretty_condensed_state_meter_handled=True,new_note_date_actual_UTC=True))
print('Checkpoint198 helperv26 and wrapperv13 prepared; old helpers unchanged, no source evaluation.')
