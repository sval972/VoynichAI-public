from pathlib import Path
import sys,ast,subprocess,json,hashlib,collections
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E930_io as io
for p,h in io.read(io.REG)['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');z=io.read(io.BASE+'/process_qualification.json')
assert q['status']==z['status']=='PASS'and q['no_actual_3x3_energy_enumeration']and z['no_actual_3x3_energy_enumeration']
assert len(q['known_models'])==7 and len(q['invalid_model_cases'])==19 and len(q['flow_cases'])==16 and len(q['auditor_corruption_refusals'])==24 and len(q['fresh_full_final_entries'])==16 and len(q['real_actor_partial_controls'])==6 and len(z['cases'])==4
tags=['OP_E930_continuity_preparation_v1','OP_E930_registration_v1','OP_E930_qualification_v1','OP_E930_process_qualification_v1']
for tag in tags:io.guard(tag)
assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/independent_audit.json').exists()and not io.local('results/E917/v1/independent_audit.json').exists()
r=io.read(io.REG);assert r['latent_mask']==365 and r['bridge_mask']==367 and r['weights']==[0,1,2]
costs=[[100,0]if (365>>i)&1 else[0,100]for i in range(9)];costs[1]=[0,1]
io.write('data/metadata/E930_owned_model.json',dict(width=3,height=3,costs=costs,weights=[0,1,2]))
io.write('data/metadata/E930_expected_minima.json',[dict(weight=0,energy=0,masks=[365],scores=[0],component_counts=[2]),dict(weight=1,energy=6,masks=[365,367],scores=[0,1],component_counts=[2,1]),dict(weight=2,energy=11,masks=[367],scores=[1],component_counts=[1])])
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E930.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E930_outer.py','tools/E930_io.py','tools/E930_audit.py','tools/E930_energy.py','tools/E930_energy_reference.py','tools/E930_worker.py','tools/E930_final_driver.py','tools/E930_control_worker.py','tools/freeze_E930.py','tools/issue_E930_launch_permit.py','tools/qualify_E930.py','tools/qualify_E930_outer.py','tools/run_with_storage_base_guard_v4.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('data/metadata','E930*'),('results/E930','*')]:paths.update(p.relative_to(R).as_posix()for p in io.local(folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'))
runtime={sys.executable};builtin=[]
for m in [json,hashlib,collections]:
 p=getattr(m,'__file__',None)
 if type(p)is str and Path(p).is_file():runtime.add(p)
 else:builtin.append(m.__name__)
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E930_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],no_file_modules=builtin,selected_runtime_fingerprints_not_full_environment=True,before_actual_3x3_energy_enumeration=True,all_ties_and_complete_final_qualified=True,source_free=True))
print('E930 source-free model and qualified whole-output code frozen; actual enumeration not run.')
