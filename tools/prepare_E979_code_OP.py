from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E979_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['E978_request.py','E978_packet.py','E978_headers_A.py','E978_headers_B.py','E978_io.py','E978_driver.py','E978_worker.py','E978_actual_driver_entry.py','E978_fixture_source_worker.py','E978_qualification_helpers.py','E978_blob_csv_A.py','E978_blob_csv_B.py','E978_blob_csv_cases.txt','authorize_E978_call.py','build_E978_OP.py','final_E978.py','freeze_E978.py','issue_E978_launch_permit.py','prepare_E978_reading.py','record_E978_reading.py','qualify_E978.py','qualify_E978_outer.py','close_E978.py','prepare_E978_stage_manifest_OP.py']
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('\r\n','\n').replace('E978','E979')
 if name=='E978_io.py':
  at=s.index(' for p in [REG,FREEZE]:');s=s[:at]+''' a=read('data/metadata/E978_process_partial.json');assert a['actual_GET_calls_started']==0 and a['original_code_freeze_ABSENT']and all(not local(p).exists()for p in a['original_missing_paths'])
'''+s[at:]
  needle=" for f in read(FREEZE)['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']";assert needle in s;s=s.replace(needle,needle+"\n from tools.E979_runtime import snapshot\n assert snapshot()==read(FREEZE)['runtime_identity_snapshot']")
 if name=='qualify_E978.py':
  s=s.replace('from tools.E918_controller import pack','from tools.E918_controller import pack\nfrom tools.E979_runtime import qualify as qualify_runtime')
  needle="dict(status='PASS',cases=cases";assert needle in s;s=s.replace(needle,"dict(status='PASS',runtime_qualification=qualify_runtime(),cases=cases")
 if name=='freeze_E978.py':
  needle="tags=['OP_E979_";at=s.index(needle)
  s=s[:at]+'''from tools.E979_runtime import snapshot
assert q['runtime_qualification']['status']=='PASS';identity=snapshot();assert identity==q['runtime_qualification']['actual_selected_runtime_snapshot'];assert Path(io.WORKER).resolve()==Path(identity['interpreter_executable']).resolve()
'''+s[at:]
  a=s.index('assert sum(io.local(p).stat().st_size');b=s.index(';io.write(io.FREEZE',a)
  s=s[:a]+"assert sum(io.local(p).stat().st_size for p in paths)<12*2**20"+s[b:]
  needle="runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)]";assert needle in s;s=s.replace(needle,"runtime_files=identity['selected_files'],runtime_identity_snapshot=identity")
 if name=='close_E978.py':
  needle="assert '277 closed scopes/22 originalP0partials'in s;s=s.replace('277 closed scopes/22 originalP0partials','278 closed scopes/22 originalP0partials',1);at=s.index('## Latest E977')";assert needle in s;s=s.replace(needle,"assert '278 closed scopes/23 originalP0partials'in s;s=s.replace('278 closed scopes/23 originalP0partials','279 closed scopes/23 originalP0partials',1);at=s.index('## Latest E978')")
  s=s.replace('278closed/22originalpartials','279closed/23originalpartials')
  s=s.replace('E976_original_partial_and_absences_preserved=True','E976_original_partial_and_absences_preserved=True,E978_original_freeze_partial_and_absences_preserved=True')
 if name.endswith('.py'):ast.parse(s)
 (R/'tools'/name.replace('E978','E979')).open('xb').write(s.encode())
ast.parse((R/'tools/E979_runtime.py').read_text('utf8'))
write('data/metadata/E979_code_preparation.json',dict(utc=now(),templates={p:sha(p)for p in ['tools/'+n for n in names]},unchanged_pinned_object_and_base64_CSV_scientific_criteria=True,new_selected_runtime_builtin_file_distinction=True,runtime_preflight_before_configs_or_freeze=True,E978_original_missing_freeze_and_all_absences_protected=True,no_source_request=True))
print('E979 separate first-request implementation prepared; original E978 untouched, runtime distinction qualified before freeze.')
