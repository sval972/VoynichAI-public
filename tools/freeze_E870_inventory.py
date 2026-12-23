from pathlib import Path
import sys,hashlib,subprocess,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E870_inventory_io as io
reg=io.read(io.REG);amend='data/metadata/E870_preimport_overlay_immutability_addendum.json'
for source in [io.REG,amend]:
 for path,h in io.read(source)['bindings'].items():assert io.sha(path)==h,path
qual=io.read(io.BASE+'/qualification_inventory.json');assert qual['status']=='PASS' and qual['source_free'] and qual['case_count']>=30 and len(qual['staged_driver_cases'])==6 and qual['no_actual_payload_inventory_or_target_imports'] and qual['all_owned_children_ended']
tags=['E870_registration_v1','OP_E870_sources_v1','E870_overlay_immutability_addendum_v1','E870_inventory_qualification_v1','E870_inventory_boundaries_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
for path in [io.BASE+'/payload_inventory',io.BASE+'/inventory_launch_permit.json',io.BASE+'/run',io.BASE+'/independent_audit.json','data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json']:assert not io.local(path).exists(),path
assert list(io.local('results/E867/v1/reading').iterdir())==[]
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
for path in [io.REG,'experiments/E870_PINNED_RUNTIME_IMPORT_PROBES_PROTOCOL.md','tools/register_E870.py','logs/storage_resume_2026_10_03/E870_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+path],cwd=R,capture_output=True,check=True).stdout==io.local(path).read_bytes()
amcommit=subprocess.run(['git','log','-1','--format=%H','--',amend],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
assert subprocess.run(['git','show',amcommit+':'+amend],cwd=R,capture_output=True,check=True).stdout==io.local(amend).read_bytes()
folder=io.BASE+'/inventory_source_documents';io.local(folder).mkdir();raw=[];total=0
for profile in reg['profiles']:
 for label,cap in [('METADATA',2**21),('RECORD',2**24)]:
  src=Path(profile[label+'_path']);assert src.resolve().is_relative_to(Path(profile['allowed_payload_root']).resolve()) and src.stat().st_size<=cap
  b=src.read_bytes();total+=len(b);assert total<=2**26 and hashlib.sha256(b).hexdigest()==profile[label+'_SHA256'];dst=folder+f"/{profile['index']:02}_{label}.bin";io.local(dst).open('xb').write(b);raw.append(dict(profile=profile['index'],label=label,original_path=src.as_posix(),copy=dst,bytes=len(b),SHA256=io.sha(dst)))
io.write(folder+'/manifest.json',dict(utc=io.now(),raw_documents=raw,no_RECORD_row_parse_or_payload_read=True,total_bytes=total))
boundary=io.read(io.BASE+'/qualification_inventory_boundaries.json');assert boundary['status']=='PASS' and boundary['reparse_injected_lstat_not_real_OS_link'] and boundary['oversize_document_not_read']
paths=list(reg['bindings'])+list(io.read(amend)['bindings'])+[io.REG,amend]+[p.relative_to(R).as_posix() for p in (R/'tools').glob('*E870*') if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
paths+=['tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E856_release_gate_contract.py','tools/run_with_storage_base_guard_v4.py']+['logs/storage_resume_2026_10_03/'+tag+s for tag in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for path in paths:
 if path.endswith('.py'):ast.parse(io.local(path).read_text(encoding='utf8'),filename=path)
runtime=io.read('data/metadata/E869_code_freeze.json')['runtime_files']
for f in runtime:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
io.write('data/metadata/E870_inventory_code_freeze.json',dict(utc=io.now(),before_actual_current_byte_inventory=True,registration_commit=commit,amendment_commit=amcommit,four_registration_git_show_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,selected_fingerprints_not_complete_OS_publisher_or_runtime_attestation=True,source_free_case_count=qual['case_count']));print(json.dumps(dict(status='INVENTORY_CODE_FROZEN',bindings=len(paths),runtime_files=len(runtime))))
