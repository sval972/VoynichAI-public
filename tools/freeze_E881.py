from pathlib import Path
import sys,ast,json,hashlib,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E881_io as io
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
assert reg['source_bytes']==43388 and reg['source_cap']==262144 and reg['summary_scalar_cap']==18000 and reg['observed_line_anchors']=={'_syscmd_ver':283,'_win32_ver':414,'win32_ver':450};assert io.sha(reg['source'])==reg['source_SHA256']
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and q['all_owned_children_ended'] and len(q['staged_failures'])==5 and q['no_actual_platform_source_parsed_or_human_viewed'] and q['reused_E865_reader5_process3_gate10_NOTfresh']
for p,h in q['reused_bindings'].items():assert io.sha(p)==h,p
for a in io.read('data/metadata/E881_release_support_manifest.json')['adapters']:assert io.sha(a['source'])==a['source_SHA256'] and io.sha(a['destination'])==a['destination_SHA256']
tags=['OP_E881_source_prep_v1','E881_registration_v1','OP_E881_release_support_v1','E881_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for p in [io.BASE+'/run',io.BASE+'/launch_permit.json',io.BASE+'/reading','cache/E881']:assert not io.local(p).exists(),p
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
for p in [io.REG,'experiments/E881_FIXED_PLATFORM_VERSION_SOURCE_REVIEW_PROTOCOL.md','tools/register_E881.py','logs/storage_resume_2026_10_03/E881_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=list(reg['bindings'])+[io.REG]+[p.relative_to(R).as_posix() for folder,pat in [('tools','*E881*'),('data/metadata','E881*')] for p in (R/folder).glob(pat) if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file() and p.suffix not in ['.pyc','.pyo']]
paths+=['tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E865_reader.py','tools/E865_io.py','tools/E856_release_gate_contract.py','tools/run_with_storage_base_guard_v4.py','tools/research_checkpoint_helpers_scoped_v5.py','tools/research_checkpoint_helpers_scoped_v4.py']+['logs/storage_resume_2026_10_03/'+tag+s for tag in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for p in paths:
 if p.startswith('tools/') and p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=io.read('data/metadata/E876_code_freeze.json')['runtime_files']
for f in runtime:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
io.write('data/metadata/E881_code_freeze.json',dict(utc=io.now(),before_actual_source_parser_workers_or_code_view=True,registration_commit=commit,four_git_show_registration_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,raw_source=dict(path=reg['source'],SHA256=reg['source_SHA256'],bytes=reg['source_bytes'],local_ignored_not_clone_availability=True),qualification_cases=q['case_count'],staged_failures=5,reused_E865_reader5_process3_gate10_NOTfresh=True,no_source_execution_or_extra_units=True));print(json.dumps(dict(status='FROZEN',bindings=len(paths),runtime_files=len(runtime),cases=q['case_count'])))
