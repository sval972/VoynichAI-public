from pathlib import Path
import sys,hashlib,subprocess,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E856_io as io
from tools.E856_runtime_identity import validate
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
for x in io.read('data/metadata/E856_adapter_build_manifest.json')['adapters']:assert io.sha(x['source'])==x['source_sha256'] and io.sha(x['destination'])==x['destination_sha256']
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and len(q['actual_stage_cases'])==5 and len(q['real_owned_process_controls'])==3 and len(q['actual_strictbyte_readers'])==5
b=io.read(io.BASE+'/qualification/release_gate/qualification.json');assert b['status']=='PASS' and b['source_free'] and b['original_E855_absent_artifacts_not_backfilled'] and len(b['actual_module_identities'])==2
tags=['E856_registration_v1','OP_E856_build_v1','E856_qualification_v1','E856_release_gate_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
for p in [io.BASE+'/run',io.BASE+'/reading',io.BASE+'/launch_permit.json',io.BASE+'/independent_audit.json','data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json']:assert not io.local(p).exists(),p
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip();assert len(commit)==40
for p in [io.REG,'experiments/E856_KNOWN_SOURCE_DESIGN_REPLACEMENT_PROTOCOL.md','tools/register_E856.py','logs/storage_resume_2026_10_03/E856_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=[p.relative_to(R).as_posix() for folder,pattern in [('tools','*E856*'),('experiments','E856*'),('data/metadata','E856*')] for p in (R/folder).glob(pattern) if p.is_file()]+[p.relative_to(R).as_posix() for p in (R/'results/E856').rglob('*') if p.is_file()]+list(reg['bindings'])
paths+=['tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/E855_contract.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E781_contract.py','tools/E781_reference.py','tools/run_with_storage_base_guard_v4.py']+['logs/storage_resume_2026_10_03/'+t+s for t in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime={}
for v in b['actual_module_identities']:
 validate(v)
 for f in v['selected_runtime_files']:
  assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256'];runtime[f['path']]=f
io.write('data/metadata/E856_code_freeze.json',dict(utc=io.now(),before_actual_registered_source_control_design_compilation=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=list(runtime.values()),module_identities=b['actual_module_identities'],builtin_json_origin_recorded_without_invented_module_file=True,scientific_design_unchanged_from_E855=True,original_E855_partial_and_absent_artifacts_preserved=True,selected_runtime_fingerprints_not_complete_OS_inventory=True));print(json.dumps(dict(files=len(paths),runtime=len(runtime),checks=q['case_count']+b['case_count'],registration_commit=commit)))
