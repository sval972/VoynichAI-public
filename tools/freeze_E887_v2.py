from pathlib import Path
import sys,json,ast,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E887_io as io
from tools.E887_preflight import layout
reg=io.read(io.REG);io.preserve_E884()
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
checks={k:io.read(io.BASE+'/'+f) for k,f in [('preflight','qualification_preflight.json'),('transport','qualification.json'),('release','qualification_release.json'),('host','qualification_host.json')]};assert all(c['status']=='PASS' and c['source_free'] for c in checks.values()) and checks['transport']['external_requests']==0 and len(checks['transport']['staged_failures'])==8 and checks['transport']['all_owned_children_ended']
for p,h in checks['transport']['reused_bindings'].items():assert io.sha(p)==h,p
prep=io.read('data/metadata/E887_parent_preparation.json');assert prep['before_freeze_or_requests'] and prep['value']['no_source_or_scope_creation'] and layout(io.BASE+'/run',io.RAW)==prep['value']['layout']
tags=['E887_registration_v1','OP_E887_support_v1','E887_preflight_qualification_v1','E887_qualification_v1','E887_release_qualification_v1','OP_E887_parent_preparation_v1','E887_host_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for p in [io.BASE+'/run',io.BASE+'/reading',io.BASE+'/launch_permit.json',io.BASE+'/independent_audit.json','cache/E887',io.RAW]:assert not io.local(p).exists(),p
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
protocols=[p for p in reg['bindings'] if p.startswith('experiments/E887_') and p.endswith('_PROTOCOL.md')];assert len(protocols)==1
for p in [io.REG,protocols[0],'tools/register_E887.py','logs/storage_resume_2026_10_03/E887_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
prior=io.read('data/metadata/E885_code_freeze.json');toolpaths=[p for p in prior['bindings'] if p.startswith('tools/') or p.startswith('src/')]
for p in toolpaths:assert io.sha(p)==prior['bindings'][p],p
failed=io.read('logs/storage_resume_2026_10_03/OP_E887_freeze_v1_guard.json');assert failed['worker_returncode']==1 and not failed['storage_events'] and not failed['stop_reason']
paths=['tools/prepare_frozen_scope_stage_OP_v2.py','logs/storage_resume_2026_10_03/OP_E887_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E887_freeze_v1_guard.json']+list(reg['bindings'])+toolpaths+[io.REG,'data/metadata/E887_parent_preparation.json','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/stage_completed_scope_OP_v5_stream.py','tools/checkpoint_selected_scopes_target1_v7_stream.py']+[p.relative_to(R).as_posix() for folder,pat in [('tools','*E887*'),('data/metadata','E887*')] for p in (R/folder).glob(pat) if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file() and p.suffix not in ['.pyc','.pyo']]
for tag in tags:paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=prior['runtime_files']
for f in runtime:assert io.identity(Path(f['path']))['SHA256']==f['sha256']
io.write('data/metadata/E887_code_freeze.json',dict(utc=io.now(),before_actual_requests=True,completed_freeze_guard_tag='OP_E887_freeze_v2',preserved_initial_stale_protocol_Git_show_failure=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,qualification_counts={k:v['case_count'] for k,v in checks.items()},staged_failures=8,source_free_external_requests=0,guarded_actual_parent_preparation_verified=True,current_layout=layout(io.BASE+'/run',io.RAW),old_E884_partial_run_empty_original_missing_preserved=True,flat_owned_reference60_native120_shared180=True,bounded_streaming_hashes=True,no_loading_or_model_admission=True));print(json.dumps(dict(status='FROZEN',bindings=len(paths),runtime_files=len(runtime))))
