from pathlib import Path
import sys,ast,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1000_io as io
from tools.E999_runtime import snapshot
from tools.E989_release_classification import classify
r=io.read(io.REG);q=io.read(io.BASE+'/qualification_v2.json');p=io.read(io.BASE+'/process_qualification.json');assert q['status']==p['status']=='PASS'and len(q['cases'])>=29 and len(p['cases'])==9
for v in [r,q,p]:
 for path,h in v['bindings'].items():assert io.sha(path)==h,path
tags=['OP_E1000_registration_v1','OP_E1000_qualification_v1','OP_E1000_finite_v2_preparation_v1','OP_E1000_qualification_v2','OP_E1000_process_qualification_v1']
for t in tags:io.guard(t)
for path in ['actual_config.json','run','independent_audit.json','launch_permit.json','reading']:assert not io.local(io.BASE+'/'+path).exists()
io.write(io.BASE+'/actual_config.json',dict(raw=r['source_paths'][0],original=r['source_paths'][1],call=io.read(r['source_paths'][2])['call']))
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E999_release_batch.py','tools/E999_runtime.py','tools/E989_release_classification.py'}
for folder,pattern in [('tools','*E1000*'),('data/metadata','E1000*'),('results/E1000','*')]:paths.update(x.relative_to(R).as_posix()for x in(R/folder).rglob(pattern)if x.is_file()and x.suffix not in ['.pyc','.pyo'])
for t in tags:paths.update('logs/storage_resume_2026_10_03/'+t+x for x in ['.log','_guard.json'])
classification=classify(paths,R);assert sum(io.local(p).stat().st_size for p in paths)+8*2**20<32*2**20
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1000_freeze_v1',**classification,local_input_hash_bindings={p:io.sha(p)for p in r['source_paths']},selected_runtime_snapshot=snapshot(),runtime_files=snapshot()['selected_files'],before_actual_cached_analysis=True,no_source_selection_or_rescue=True))
print('E1000 diagnostic frozen before actual cached analysis; no E999 repair.')
