from pathlib import Path
import sys,hashlib,subprocess,json,ast,_json,_hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E855_io as io
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and len(q['actual_stage_cases'])==5 and len(q['real_owned_process_controls'])==3 and len(q['actual_strictbyte_readers'])==5 and not q['actual_control_design_compilation_from_registered_source_inputs']
tags=['E855_registration_v1','E855_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for p in [io.BASE+'/run',io.BASE+'/reading',io.BASE+'/independent_audit.json']:assert not io.local(p).exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip();assert len(commit)==40
for p in [io.REG,'experiments/E855_KNOWN_SOURCE_CONTROL_SPECIFICATION_PROTOCOL.md','tools/register_E855.py','logs/storage_resume_2026_10_03/E855_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=[p.relative_to(R).as_posix() for folder,pattern in [('tools','*E855*'),('experiments','E855*'),('data/metadata','E855*')] for p in (R/folder).glob(pattern) if p.is_file()]+[p.relative_to(R).as_posix() for p in (R/'results/E855').rglob('*') if p.is_file()]+list(reg['bindings'])
paths+=['tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E781_contract.py','tools/E781_reference.py','tools/run_with_storage_base_guard_v4.py']+['logs/storage_resume_2026_10_03/'+t+s for t in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
files=[Path(sys.executable),Path(io.BUNDLED),Path(json.__file__),Path(json.decoder.__file__),Path(json.encoder.__file__),Path(_json.__file__),Path(_hashlib.__file__)]
v=subprocess.run([io.BUNDLED,'-X','utf8','-c','import json,_json,_hashlib;print(json.dumps([json.__file__,json.decoder.__file__,json.encoder.__file__,_json.__file__,_hashlib.__file__]))'],cwd=R,capture_output=True,check=True);files += [Path(p) for p in json.loads(v.stdout)]
runtime=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set(files))]
io.write('data/metadata/E855_code_freeze.json',dict(utc=io.now(),before_actual_registered_source_control_design_compilation=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,selected_runtime_fingerprints_not_complete_OS_inventory=True));print(json.dumps(dict(files=len(paths),runtime=len(runtime),checks=q['case_count'],registration_commit=commit)))
