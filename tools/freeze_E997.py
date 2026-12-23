from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E997_io as io
from tools.E997_runtime import snapshot
from tools.E989_release_classification import classify
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
m=io.read(io.BASE+'/math_qualification.json');v=io.read(io.BASE+'/input_qualification.json');q=io.read(io.BASE+'/qualification.json');o=io.read(io.BASE+'/outer_qualification.json');b=io.read(io.BASE+'/release_order_qualification.json')
assert all(x['status']=='PASS'for x in [m,v,q,o,b]);assert m['owned_models']==257 and m['owned_message_memberships']==17434 and m['strict_frame_refusals']==18 and m['explicit_cap_and_time_censors']==14 and v['reader_cap_refusals']==6 and len(v['cases'])>=45
for path,field in [('math_qualification.json','algorithm_bindings'),('input_qualification.json','code_bindings'),('release_order_qualification.json','code_bindings')]:
 for p,h in io.read(io.BASE+'/'+path)[field].items():assert io.sha(p)==h,p
assert len(q['fresh_full_outer_flows'])==4 and q['owned_complete_frame_censor_is_None_not_false_zero']and len(q['real_both_position_partial_controls'])==6 and len(q['real_disagreement_controls'])==3 and q['full_ledger_bytes_missing_mutation_and_logical_cap_refusal']and q['bounded_view_and_overcap_refusal']and q['report_qualification']['status']==q['runtime_qualification']['status']=='PASS'and q['all_owned_children_ended']
assert len(o['fresh_full_outer_entries'])==4 and len(o['failed_or_missing_or_deadline_controls'])==5 and o['all_owned_children_ended']and b['batch']['status']=='PASS'and b['strict_terminal_order_controls']==4
presentation=io.BASE+'/qualification/presentation';i=io.read(presentation+'/intent.json');t=io.read(presentation+'/tool_return.json');assert t['exit_code']==0 and t['output'].encode('ascii')==io.local(i['path']).read_bytes()and len(t['output'])==4096 and io.sha(i['path'])==i['SHA256']
tags=['OP_E997_'+s+'_v1'for s in ['registration','math_qualification','input_qualification','framework_preparation','disclosure_preparation','release_order_preparation','stage_preparation','build','qualification','outer_qualification','presentation_preparation']]
for tag in tags:io.guard(tag)
for path in ['run','independent_audit.json','launch_permit.json','reading','final_config.json']:assert not io.local(io.BASE+'/'+path).exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E997.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
old=io.read('data/metadata/E996_code_freeze.json');paths=set(r['bindings'])|set(old['active_executable_code_paths'])|{'data/metadata/E996_code_freeze.json',io.REG,'tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py','tools/research_checkpoint_helpers_scoped_v6_stream.py'}
for folder,pattern in [('tools','*E997*'),('data/metadata','E997*'),('experiments','E997*'),('results/E997','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:
 paths.update('logs/storage_resume_2026_10_03/'+tag+v for v in ['.log','_guard.json']);folder=io.local('logs/stage_dispatch/'+tag)
 if folder.is_dir():paths.update(p.relative_to(R).as_posix()for p in folder.iterdir()if p.is_file())
assert sum(io.local(p).stat().st_size for p in paths)+16*2**20+4096<r['scope_storage_cap'];classification=classify(paths,R);rt=snapshot()
io.write(io.BASE+'/final_config.json',dict(version='E997_IMMUTABLE_OUTER_V1',source=io.SOURCE,out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json'));paths.add(io.BASE+'/final_config.json');classification=classify(paths,R)
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E997_freeze_v1',registration_commit=commit,bindings=classification['bindings'],active_executable_code_paths=classification['active_executable_code_paths'],inert_hashed_artifact_paths=classification['inert_hashed_artifact_paths'],local_input_hash_bindings={},runtime_files=rt['selected_files'],selected_runtime_snapshot=rt,before_actual_fixed_control_language_analysis=True,no_native_input_or_new_key_search=True,shared_direct_DP_is_third_method_not_independent_source=True))
print('E997 fixed-pair language test frozen before actual model/key decoding; native bodies remain closed.')
