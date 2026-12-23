from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,sha,now
names=['E880_io.py','E880_runtime.py','E880_worker.py','E880_reference.py','E880_reference_checks.py','E880_admission.py','E880_fixtures.py','E880_control_worker.py','qualify_E880_controls.py','run_E880.py','run_E880_final.py','prepare_E880_reading.py','record_E880_reading.py','issue_E880_launch_permit.py','E880_verify.py','audit_E880.py']
rows=[]
for name in names:
 src='tools/'+name;dst=src.replace('E880','E883');body=(R/src).read_text(encoding='utf8').replace('E880','E883');ast.parse(body);(R/dst).open('x',encoding='utf8').write(body);rows.append(dict(source=src,source_SHA256=sha(src),destination=dst,initial_renamed_SHA256=sha(dst)))
for suffix,body in {'null_sink':'from tools.E877_null_sink import Admission,check,independently_valid,fake_ready\n','policy':'from tools.E880_policy import Policy,redirect,ProcessObservationCap\n','index':'from tools.E880_index import merge_current\n'}.items():(R/('tools/E883_'+suffix+'.py')).open('x',encoding='utf8').write(body)
write('data/metadata/E883_support_creation_manifest.json',dict(utc=now(),renamed_sources=rows,prospective_changes_before_qualification=True));print(json.dumps(dict(created=len(rows)+3)))
