from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,sha,now
names=['E877_io.py','E877_runtime.py','E877_worker.py','E877_reference.py','E877_reference_checks.py','E877_admission.py','E877_fixtures.py','E877_control_worker.py','qualify_E877_controls.py','run_E877.py','run_E877_final.py','prepare_E877_reading.py','record_E877_reading.py','issue_E877_launch_permit.py']
rows=[]
for name in names:
 src='tools/'+name;dst=src.replace('E877','E880');body=(R/src).read_text(encoding='utf8').replace('E877','E880');ast.parse(body);(R/dst).open('x',encoding='utf8').write(body);rows.append(dict(source=src,source_SHA256=sha(src),destination=dst,initial_renamed_SHA256=sha(dst),literal_scope_rename_at_creation=True,prospective_changes_follow_before_qualification=True))
dst=R/'tools/E880_null_sink.py';dst.open('x',encoding='utf8').write('from tools.E877_null_sink import Admission,check,independently_valid,fake_ready\n')
write('data/metadata/E880_support_creation_manifest.json',dict(utc=now(),adapters=rows,unchanged_null_helper_reused='tools/E877_null_sink.py',null_helper_SHA256=sha('tools/E877_null_sink.py'),before_qualification_or_actual_imports=True,not_final_immutable_freeze=True));print(json.dumps(dict(created=len(rows)+1)))
