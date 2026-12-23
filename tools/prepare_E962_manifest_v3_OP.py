from pathlib import Path
import sys,json,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E962_io as io
assert not io.local(io.BASE+'/raw').exists()
p='data/metadata/E962_stage_manifest.json';io.local('data/metadata/E962_stage_manifest_before_guard_binding_v3.json').open('xb').write(io.local(p).read_bytes());m=io.read(p)
s=io.local('tools/close_E962.py').read_bytes().decode();s=s.replace("tag='OP_E962_'+suffix+'_v1';io.guard(tag)","tag='OP_E962_'+suffix+('_v2'if suffix in ['qualification','outer_qualification','freeze']else'_v3'if suffix=='stage_preparation'else'_v1');io.guard(tag)");ast.parse(s);io.local('tools/close_E962_v2.py').open('xb').write(s.encode())
for name in ['qualify_E962_v2.py','qualify_E962_outer_v2.py']:
 path=io.local('tools/'+name);old=path.read_bytes();io.local('data/metadata/E962_'+name+'_before_guard_binding.txt').open('xb').write(old);new=old.decode().replace('close_E962.py','close_E962_v2.py');path.write_bytes(new.encode())
path=io.local('tools/freeze_E962_v2.py');old=path.read_bytes();io.local('data/metadata/E962_freeze_before_guard_binding_v3.txt').open('xb').write(old);new=old.decode().replace("replace('stage_preparation_v1','stage_preparation_v2')","replace('stage_preparation_v1','stage_preparation_v3')");path.write_bytes(new.encode())
for row in m['stages']:
 if row['phase']=='closure':row.update(version=2,script='tools/close_E962_v2.py',guard_tag='OP_E962_closure_v2')
 row['script_sha256']=io.sha(row['script'])
io.local(p).write_bytes((json.dumps(m,indent=2)+'\n').encode());io.write('data/metadata/E962_guard_binding_revision_v3.json',dict(utc=io.now(),qualification_v2_not_yet_executed=True,completed_failure_kept=True,closure_and_freeze_bind_successful_versioned_guards=True,exact_owned_closure_entry_updated_before_testing=True,no_request=True));print('E962 unfrozen guard lineage aligned before v2 qualifications; original manifest/code preserved.')
