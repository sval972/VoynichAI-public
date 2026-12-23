from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,sha,now
names=['E884_io.py','E884_transport.py','E884_acquire.py','E884_reference.py','E884_fixtures.py','E884_worker.py','E884_verify.py','E884_reader.py','run_E884.py','run_E884_final.py','prepare_E884_reading.py','record_E884_reading.py','issue_E884_launch_permit.py','audit_E884.py','qualify_E884.py','qualify_E884_release.py']
rows=[]
for name in names:
 old='tools/'+name;new=old.replace('E884','E885');s=(R/old).read_text(encoding='utf8').replace('E884','E885')
 if name=='run_E884.py':s=s.replace(" io.local(out).mkdir();io.local(raw).mkdir();", " from tools.E885_preflight import layout\n layout(out,raw)\n io.local(out).mkdir();io.local(raw).mkdir();")
 if name=='issue_E884_launch_permit.py':s=s.replace("io.verify();fp=", "from tools.E885_preflight import layout\nlayout(io.BASE+'/run',io.RAW);assert not (R/'cache/E885').exists()\nio.verify();fp=")
 if name=='E884_io.py':s=s.replace('def verify():','def preserve_E884():\n a=read(\'data/metadata/E884_process_partial.json\');assert a[\'actual_GETs_started\']==0 and a[\'P0\']==\'PARTIAL_PRELAUNCH_FILESYSTEM_READINESS\'\n for p in a[\'original_missing_paths\']:assert not local(p).exists(),p\n assert list(local(\'results/E884/v1/run\').iterdir())==[] and not local(\'data/raw/local_models/E884\').exists()\ndef verify():\n preserve_E884()')
 if name=='audit_E884.py':s=s.replace('total_original_P0_partial_scopes=14','total_original_P0_partial_scopes=15')
 ast.parse(s);(R/new).open('x',encoding='utf8').write(s);rows.append(dict(source=old,source_SHA256=sha(old),destination=new,initial_SHA256=sha(new),scope_rename_and_explicit_preflight_integration=True))
write('data/metadata/E885_support_creation_manifest.json',dict(utc=now(),source_editions=rows,before_qualification_or_parent_preparation=True,old_E884_frozen_files_unchanged=True));print(json.dumps(dict(created=len(rows))))
