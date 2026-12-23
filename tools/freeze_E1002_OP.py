from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1002_io as io
from tools.E999_runtime import snapshot
from tools.E989_release_classification import classify
r=io.read(io.REG);f=io.read(io.BASE+'/frame_qualification.json');p=io.read(io.BASE+'/process_qualification.json');a=io.read(io.BASE+'/assessment_qualification.json');js=io.read(io.BASE+'/capture_syntax_qualification.json');assert f['status']==p['status']==a['status']=='PASS'and len(f['cases'])>=26 and len(p['cases'])==11 and len(a['refusals'])==8 and js['status']=='PASS_SYNTAX_ONLY'and js['executed']is False and js['SHA256']==io.sha('data/metadata/E1002_capture_code.js.txt')
for v in [r,f,p,a]:
 for path,h in v['bindings'].items():assert io.sha(path)==h,path
tags=['OP_E1002_registration_v1','OP_E1002_frame_qualification_v1','OP_E1002_process_qualification_v1','OP_E1002_assessment_qualification_v1','OP_E1002_capture_preparation_v1']
for tag in tags:io.guard(tag)
for name in ['actual_config.json','raw','tool_intent.json','run','independent_audit.json','launch_permit.json','reading','manual_assessment.json','documentary_final.json']:assert not io.local(io.BASE+'/'+name).exists()
old='results/E999/v1/qualification/presentation/';i=io.read(old+'intent.json');t=io.read(old+'tool_return.json');assert t['exit_code']==0 and t['output'].encode('ascii')==io.local(i['path']).read_bytes()and len(t['output'])==4096 and io.sha(i['path'])==i['SHA256']
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for path in [io.REG,r['protocol_path'],'tools/register_E1002.py']:assert subprocess.run(['git','show',commit+':'+path],cwd=R,capture_output=True,check=True).stdout==io.local(path).read_bytes()
io.write(io.BASE+'/actual_config.json',dict(raw=io.BASE+'/raw/0.json',original=io.BASE+'/raw/return_value.json',call=io.read(io.SOURCE)['call']))
paths=set(r['bindings'])|set(io.read('data/metadata/E1001_code_freeze.json')['active_executable_code_paths'])|{io.REG,'tools/E1000_frame_A.py','tools/E1000_frame_B.py','tools/E999_runtime.py','tools/E999_release_batch.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py',old+'intent.json',old+'tool_return.json',i['path']}
for folder,pattern in [('tools','*E1002*'),('data/metadata','E1002*'),('results/E1002','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+x for x in ['.log','_guard.json'])
assert sum(io.local(p).stat().st_size for p in paths)+16*2**20<64*2**20;classification=classify(paths,R);jsfile='data/metadata/E1002_capture_code.js.txt';classification['inert_hashed_artifact_paths'].remove(jsfile);rt=snapshot();io.write(io.FREEZE,dict(utc=io.now(),registration_commit=commit,completed_freeze_guard_tag='OP_E1002_freeze_v1',**classification,active_managed_orchestration_source_paths=[jsfile],local_input_hash_bindings={},selected_runtime_snapshot=rt,runtime_files=rt['selected_files'],before_sole_documentary_open=True,no_data_native_or_H012_admission=True))
print('E1002 sole documentary open/window release frozen before external access.')
