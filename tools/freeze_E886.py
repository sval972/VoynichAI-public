from pathlib import Path
import sys,json,ast,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E886_io as io
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
for s in reg['sources']:assert io.identity(io.local(s['path']),reg['source_byte_cap'])=={k:s[k] for k in ['bytes','SHA256']}
c=io.read(io.BASE+'/qualification.json');assert c['status']=='PASS' and c['source_free'] and c['external_requests_actual_metadata_semantic_reads']==0 and len(c['staged_failures'])==5 and c['all_owned_children_ended']
for p,h in c['reused_bindings'].items():assert io.sha(p)==h,p
tags=['E886_registration_v1','E886_qualification_v1','OP_E886_support_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for p in [io.BASE+'/run',io.BASE+'/reading',io.BASE+'/launch_permit.json',io.BASE+'/independent_audit.json','cache/E886']:assert not io.local(p).exists(),p
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
for p in [io.REG,'experiments/E886_RETAINED_REDIRECT_REFUSAL_METADATA_PROTOCOL.md','tools/register_E886.py','logs/storage_resume_2026_10_03/E886_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
prior=io.read('data/metadata/E885_code_freeze.json');tools=[p for p in prior['bindings'] if p.startswith('tools/') or p.startswith('src/')]
for p in tools:assert io.sha(p)==prior['bindings'][p],p
paths=list(reg['bindings'])+tools+[io.REG,'tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/stage_completed_scope_OP_v5_stream.py','tools/checkpoint_selected_scopes_target1_v7_stream.py']+[p.relative_to(R).as_posix() for folder,pat in [('tools','*E886*'),('data/metadata','E886*')] for p in (R/folder).glob(pat) if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file() and p.suffix not in ['.pyc','.pyo']]
for tag in tags:paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=io.read('data/metadata/E882_code_freeze.json')['runtime_files']
for f in runtime:assert io.identity(Path(f['path']))['SHA256']==f['sha256']
io.write('data/metadata/E886_code_freeze.json',dict(utc=io.now(),before_actual_semantic_metadata_reads=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,qualification_case_count=c['case_count'],staged_failures=5,source_free_actual_metadata_semantic_reads=0,retained_JSON_not_wire_header_octets=True,no_new_request_or_host_admission=True));print(json.dumps(dict(status='FROZEN',bindings=len(paths),runtime_files=len(runtime))))
