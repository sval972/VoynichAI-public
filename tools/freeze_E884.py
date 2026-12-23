from pathlib import Path
import sys,json,ast,subprocess,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E884_io as io
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
completion=io.read('data/metadata/E884_registration_completion.json');assert completion['status']=='REGISTERED_COMPLETE_BEFORE_IMPLEMENTATION'
for p,h in completion['bindings'].items():assert io.sha(p)==h,p
checks={k:io.read(io.BASE+'/'+f) for k,f in [('transport','qualification.json'),('release','qualification_release.json')]};assert all(c['status']=='PASS' and c['source_free'] for c in checks.values()) and checks['transport']['external_requests']==0 and len(checks['transport']['staged_failures'])==8 and checks['transport']['all_owned_children_ended']
for p,h in checks['transport']['reused_bindings'].items():assert io.sha(p)==h,p
tags=['OP_E884_registration_completion_v1','E884_qualification_v1','E884_release_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
g=io.read('logs/storage_resume_2026_10_03/E884_registration_v1_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason']
for p in [io.BASE+'/run',io.BASE+'/reading',io.BASE+'/launch_permit.json',io.BASE+'/independent_audit.json','cache/E884',io.RAW]:assert not io.local(p).exists(),p
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
for p in [io.REG,'experiments/E884_PINNED_WEIGHT_ACQUISITION_IDENTITY_PROTOCOL.md','tools/register_E884.py','data/metadata/E884_registration_completion.json','logs/storage_resume_2026_10_03/OP_E884_registration_completion_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
prior=io.read('data/metadata/E883_code_freeze.json');toolpaths=[p for p in prior['bindings'] if p.startswith('tools/') or p.startswith('src/')]
for p in toolpaths:assert io.sha(p)==prior['bindings'][p],p
paths=list(reg['bindings'])+toolpaths+[io.REG,'data/metadata/E884_registration_completion.json','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/stage_completed_scope_OP_v5_stream.py','tools/checkpoint_selected_scopes_target1_v6_stream.py']+[p.relative_to(R).as_posix() for folder,pat in [('tools','*E884*'),('data/metadata','E884*')] for p in (R/folder).glob(pat) if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file() and p.suffix not in ['.pyc','.pyo']]
for tag in tags+['E884_registration_v1']:paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=prior['runtime_files']
for f in runtime:assert io.identity(Path(f['path']))['SHA256']==f['sha256']
n=reg['native'];assert io.identity(Path(n['path']))=={k:n[k] for k in ['bytes','SHA256']};runtime=runtime+[dict(path=n['path'],sha256=n['SHA256'],role='native_hash_utility_current_bytes')]
io.write('data/metadata/E884_code_freeze.json',dict(utc=io.now(),before_actual_requests=True,registration_commit=commit,five_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,qualification_counts={k:v['case_count'] for k,v in checks.items()},staged_failures=8,source_free_external_requests=0,original_failed_registration_and_additive_completion_preserved=True,flat_owned_reference60_native120_shared180=True,bounded_streaming_hashes=True,no_loading_or_model_admission=True));print(json.dumps(dict(status='FROZEN',bindings=len(paths),runtime_files=len(runtime))))
