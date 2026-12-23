from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
reg=read('data/metadata/E856_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
files=['E855_io.py','E855_contract.py','E855_reference.py','E855_worker.py','run_E855.py','E855_verify.py','E855_reader.py','record_E855_reading.py','audit_E855.py','run_E855_final.py','prepare_E855_reading.py','qualify_E855.py'];manifest=[]
for name in files:
 source='tools/'+name;dest=source.replace('E855','E856');s=(R/source).read_text(encoding='utf8');count=s.count('E855');s=s.replace('E855','E856');changes=[]
 if name=='E855_io.py':
  old=" for f in read('data/metadata/E856_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']";assert old in s;s=s.replace(old,old+"\n from tools.E856_runtime_identity import identify\n current=identify();identities=read('data/metadata/E856_code_freeze.json')['module_identities'];assert current in identities,'runtime module origins differ'")
  s+='''
def assert_launch_permit():
 p=read(BASE+'/launch_permit.json');g=read('logs/storage_resume_2026_10_03/OP_E856_launch_gate_v1_guard.json');assert p['code_freeze_sha256']==sha('data/metadata/E856_code_freeze.json') and p['freeze_guard_sha256']==sha('logs/storage_resume_2026_10_03/OP_E856_freeze_v1_guard.json') and g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and p['creator_pid']==g['worker_pid'] and g['started_utc']<=p['utc']<=g['finished_utc']<now()
''';changes.append('runtimeorigins and completedlaunchpermit checks added')
 if name=='run_E855.py':
  old="if not io.synthetic(out):assert out==io.BASE+'/run' and source=='ACTUAL_REGISTERED_INPUTS';io.verify()";assert old in s;s=s.replace(old,old+';io.assert_launch_permit()');changes.append('actualpipeline requirescompletedlaunchpermit beforemkdir')
 if name=='audit_E855.py':
  old="paths += ['logs/storage_resume_2026_10_03/'+t+s for t in ['OP_E856_freeze_v1','E856_pipeline_v1'] for s in ['.log','_guard.json']]";assert old in s;s=s.replace(old,"paths += [io.BASE+'/launch_permit.json']+['logs/storage_resume_2026_10_03/'+t+s for t in ['OP_E856_freeze_v1','OP_E856_launch_gate_v1','E856_pipeline_v1'] for s in ['.log','_guard.json']]");changes.append('actualfinal bindslaunchpermit andcompletedgate receipts')
 (R/dest).open('xb').write((s.rstrip()+'\n').encode());manifest.append(dict(source=source,source_sha256=sha(source),destination=dest,destination_sha256=sha(dest),scope_label_replacements=count,prospective_changes=changes))
write('data/metadata/E856_adapter_build_manifest.json',dict(utc=now(),before_actual_source_design_compilation=True,adapters=manifest,scientific_design_contracts_unchanged_except_scope_labels=True,E855_original_partial_bytes_and_missing_paths_unchanged=True));print(json.dumps(dict(adapters=len(files))))
