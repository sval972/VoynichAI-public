from pathlib import Path
import sys,ast,hashlib,json,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E848_io as io
reg=io.read('data/metadata/E848_preregistration.json');last=None
for tag,script in [('E848_registration_v1','tools/register_E848.py'),('E848_qualification_v1','tools/qualify_E848.py')]:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['script']==script and type(g['worker_returncode'])is int and g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
 if last:assert last<=g['started_utc']
 else:assert g['started_utc']<=reg['utc']<=g['finished_utc']
 last=g['finished_utc']
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and q['real_network_requests']==0 and q['actual_worker_and_corruption_cases']==2 and q['partial_branches']==3 and len(q['real_owned_process_controls'])==3 and len(q['actual_reader_cases'])==5
for p in [io.BASE+'/run',io.BASE+'/independent_audit.json',io.BASE+'/reading']:assert not io.local(p).exists()
commit=subprocess.run(['git','log','-1','--format=%H','--','data/metadata/E848_preregistration.json'],cwd=R,check=True,capture_output=True,text=True).stdout.strip();assert len(commit)==40
for p in ['data/metadata/E848_preregistration.json','experiments/E848_OFFLINE_MODEL_METADATA_PREDICATE_AUDIT_PROTOCOL.md','tools/register_E848.py','logs/storage_resume_2026_10_03/E848_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,check=True,capture_output=True).stdout==io.local(p).read_bytes()
paths=[p.relative_to(R).as_posix() for p in (R/'tools').glob('*E848*.py')]+['tools/E781_contract.py','tools/E781_reference.py','tools/E844_io.py','tools/E843_io.py','tools/LR156_contract.py','tools/LR156_reference.py','tools/LR154_reference.py','tools/run_with_storage_base_guard_v4.py','data/metadata/E848_preregistration.json','experiments/E848_OFFLINE_MODEL_METADATA_PREDICATE_AUDIT_PROTOCOL.md']
paths+=['logs/storage_resume_2026_10_03/'+t+x for t in ['E848_registration_v1','E848_qualification_v1'] for x in ['.log','_guard.json']];paths+=[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=[dict(path=Path(sys.executable).as_posix(),bytes=Path(sys.executable).stat().st_size,sha256=hashlib.sha256(Path(sys.executable).read_bytes()).hexdigest())]
io.write('data/metadata/E848_code_freeze.json',dict(utc=io.now(),before_actual_offline_analysis=True,registration_commit=commit,registration_commit_verified_by_four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,selected_fingerprints_not_full_environment=True));print(json.dumps(dict(files=len(paths),runtime=len(runtime),checks=q['case_count'],registration_commit=commit)))
