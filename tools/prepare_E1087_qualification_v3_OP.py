from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1087_io as io
assert io.read('logs/storage_resume_2026_10_03/OP_E1087_qualification_v2_guard.json')['worker_returncode']==1
assert not io.local('data/metadata/E1087_qualification_v2.json').exists()
t=io.local('tools/qualify_E1087_v2_OP.py').read_text().replace("folder=root+'/qualification_v2'","folder=root+'/qualification_v3'").replace('E1087_runtime_union.json','E1087_runtime_union_v3.json').replace('E1087_qualification_v2.json','E1087_qualification_v3.json');io.local('tools/qualify_E1087_v3_OP.py').open('x',encoding='utf8',newline='\n').write(t)
for name in ['E1087_lifecycle.py','close_E1087_OP.py']:
    p=io.local('tools/'+name);old=p.read_text();io.local('tools/'+name.replace('.py','_pre_v3.py')).open('x',encoding='utf8',newline='\n').write(old);p.write_text(old.replace('E1087_qualification_v2.json','E1087_qualification_v3.json').replace('OP_E1087_qualification_v2','OP_E1087_qualification_v3').replace('Qualification v2 passed','Qualification v3 passed').replace('fresh v2 uses separate output paths','fresh v3 uses separate output paths').replace('Freeze requires v2.','V2 completed its controls but its bookkeeping collided with the existing union file; that failed edition remains unchanged. Freeze requires completed v3.'),encoding='utf8',newline='\n')
io.local('experiments/E1087_OWNED_UNION_COLLISION_REFINEMENT.md').open('x',encoding='utf8',newline='\n').write('''# E1087 owned union-output collision

Owned v2 finished both context control runs and union hash verification, then
its exclusive writer refused the original v1 runtime_union path. The original
union, v1/v2 code, owned results and failed v2 guard/log remain unchanged. Fresh
v3 uses fresh qualification and union metadata paths; it reruns both actual
context controls, union verification and whole current code syntax. Freeze now
requires completed v3. No gate/capsule/reader prediction changed, no source or
E1086 original worker was used, and no exclusive artifact was deleted/overwritten.
''')
print('E1087 failed owned union bookkeeping preserved; fresh complete v3 qualification prepared.')
