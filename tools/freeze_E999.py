from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E999_io as io
from tools.E999_runtime import snapshot
from tools.E989_release_classification import classify
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
s=io.read(io.BASE+'/selector_qualification_v2.json');q=io.read(io.BASE+'/qualification.json');o=io.read(io.BASE+'/outer_qualification.json');b=io.read(io.BASE+'/release_order_qualification.json');js=io.read(io.BASE+'/capture_syntax_qualification.json')
assert all(v['status']=='PASS'for v in [s,q,o,b])and js['status']=='PASS_SYNTAX_ONLY'and js['executed']is False and js['SHA256']==io.sha('data/metadata/E999_capture_code.js.txt')and len(s['cases'])>=45
for p,h in s['algorithm_bindings'].items():assert io.sha(p)==h,p
for p,h in b['code_bindings'].items():assert io.sha(p)==h,p
assert len(q['fresh_full_outer_flows'])==6 and len(q['source_contract_refusals'])==7 and len(q['real_both_position_partial_controls'])==6 and len(q['real_disagreement_controls'])==3 and q['full_ledger_missing_mutation_bytes_and_overcap']and q['report_qualification']['status']==q['runtime_qualification']['status']=='PASS'and q['all_owned_children_ended']
assert len(o['fresh_full_outer_entries'])==4 and len(o['failed_or_missing_or_deadline_controls'])==5 and o['all_owned_children_ended']and b['batch']['status']=='PASS'and b['strict_terminal_order_controls']==4
p=io.BASE+'/qualification/presentation';i=io.read(p+'/intent.json');t=io.read(p+'/tool_return.json');assert t['exit_code']==0 and t['output'].encode('ascii')==io.local(i['path']).read_bytes()and len(t['output'])==4096 and io.sha(i['path'])==i['SHA256']
tags=['OP_E999_'+v+'_v1'for v in ['source_review','registration','selector_preparation','selector_qualification','boundary_v2_preparation','framework_preparation','outer_preparation','release_order_preparation','stage_preparation','build','qualification','outer_qualification','presentation_preparation']]+['OP_E999_selector_qualification_v2']
for tag in tags:io.guard(tag)
for path in ['run','raw','tool_intent.json','independent_audit.json','launch_permit.json','reading','final_config.json']:assert not io.local(io.BASE+'/'+path).exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E999.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=set(r['bindings'])|set(io.read('data/metadata/E998_code_freeze.json')['active_executable_code_paths'])|{io.REG,'data/metadata/E998_code_freeze.json','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py','tools/research_checkpoint_helpers_scoped_v6_stream.py'}
for folder,pattern in [('tools','*E999*'),('data/metadata','E999*'),('experiments','E999*'),('results/E999','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:
 paths.update('logs/storage_resume_2026_10_03/'+tag+v for v in ['.log','_guard.json']);folder=io.local('logs/stage_dispatch/'+tag)
 if folder.is_dir():paths.update(p.relative_to(R).as_posix()for p in folder.iterdir()if p.is_file())
assert sum(io.local(p).stat().st_size for p in paths)+16*2**20+4096<r['scope_storage_cap'];classification=classify(paths,R);rt=snapshot()
io.write(io.BASE+'/final_config.json',dict(version='E999_IMMUTABLE_OUTER_V1',source=io.SOURCE,out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json'));paths.add(io.BASE+'/final_config.json');classification=classify(paths,R);code='data/metadata/E999_capture_code.js.txt';classification['inert_hashed_artifact_paths'].remove(code)
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E999_freeze_v1',registration_commit=commit,bindings=classification['bindings'],active_executable_code_paths=classification['active_executable_code_paths'],active_managed_orchestration_source_paths=[code],inert_hashed_artifact_paths=classification['inert_hashed_artifact_paths'],local_input_hash_bindings={},runtime_files=rt['selected_files'],selected_runtime_snapshot=rt,before_sole_managed_locator_call=True,no_dataset_page_asset_native_or_annotation_admission=True,managed_backend_wire_requests_and_source_HTML_not_attested=True))
print('E999 one-search metadata release frozen before any external call; JSorchestration active and separately syntax checked.')
