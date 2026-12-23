from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
old='tools/checkpoint_selected_scopes_target1_v34_stream.py';s=(R/old).read_text();needle='def selected_runtime_records(scope):\n';replacement=needle+" if scope=='E1011':\n  path='data/metadata/E1011_code_freeze_v3.json';f=read(path);assert sha(path)==read('results/E1011/v1/independent_audit.json')['bindings'][path]\n  return [dict(path=f['runtime']['path'],sha256=f['runtime']['SHA256'])]\n"
assert s.count(needle)==1;s=s.replace(needle,replacement).replace("e.get('native_example_membership')in ['NOT_VERIFIED_CONSERVATIVE_CODE_QUARANTINE','NOT_VERIFIED']","e.get('native_example_membership',e.get('native_membership'))in ['NOT_VERIFIED_CONSERVATIVE_CODE_QUARANTINE','NOT_VERIFIED']")
dest='tools/checkpoint_selected_scopes_target1_v35_stream.py';(R/dest).open('x',encoding='utf8',newline='\n').write(s)
nextold='tools/checkpoint_next_closed_scope_OP_v21.py';nextnew='tools/checkpoint_next_closed_scope_OP_v22.py';(R/nextnew).open('x',encoding='utf8',newline='\n').write((R/nextold).read_text().replace('checkpoint_selected_scopes_target1_v34_stream','checkpoint_selected_scopes_target1_v35_stream'))
wrapper=(R/'tools/checkpoint_E1011_OP.py').read_text().replace('checkpoint_next_closed_scope_OP_v21.py','checkpoint_next_closed_scope_OP_v22.py');(R/'tools/checkpoint_E1011_v2_OP.py').open('x',encoding='utf8',newline='\n').write(wrapper)
from tools.checkpoint_selected_scopes_target1_v35_stream import selected_runtime_records,public_example_status
r=selected_runtime_records('E1011');assert len(r)==1 and public_example_status([dict(native_membership='NOT_VERIFIED')]) is None and public_example_status([dict(native_example_membership='NOT_VERIFIED')]) is None and public_example_status([{}]) is False
write('data/metadata/OP_checkpoint227_schema_adapter.json',dict(utc=now(),reason='Original checkpoint attempt failed runtime_files schema lookup; original failed log/guard retained, checkpoint227 artifacts still absent. Select actual immutable E1011 v3 runtime dictionary, recognize its explicit NOT_VERIFIED native_membership key; no source/scientific/report mutation.',old_helpers={p:sha(p) for p in [old,nextold]},new_helpers={p:sha(p) for p in [dest,nextnew,'tools/checkpoint_E1011_v2_OP.py']},original_checkpoint_guard_SHA256=sha('logs/storage_resume_2026_10_03/OP_checkpoint227_v1_guard.json'),owned_schema_controls='PASS'))
print('Prospective checkpoint adapter passed actual frozen-runtime binding and tri-state schema controls.')
