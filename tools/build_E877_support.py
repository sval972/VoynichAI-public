from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,sha,now
names=['E875_io.py','E875_policy.py','E875_runtime.py','E875_worker.py','E875_reference.py','E875_reference_checks.py','E875_admission.py','E875_verify.py','E875_reader.py','E875_fixtures.py','E875_control_worker.py','run_E875.py','run_E875_final.py','audit_E875.py','prepare_E875_reading.py','record_E875_reading.py','issue_E875_launch_permit.py','qualify_E875_controls.py','qualify_E875_algorithms.py','qualify_E875_stages.py','qualify_E875_release_contracts.py']
rows=[]
for name in names:
 src='tools/'+name;dst=src.replace('E875','E877');body=(R/src).read_text(encoding='utf8').replace('E875','E877');ast.parse(body,filename=dst);(R/dst).open('x',encoding='utf8').write(body);rows.append(dict(source=src,source_SHA256=sha(src),destination=dst,initial_renamed_SHA256=sha(dst),literal_scope_rename_at_creation=True,prospective_E877_modifications_follow_before_qualification=True))
write('data/metadata/E877_support_creation_manifest.json',dict(utc=now(),adapters=rows,before_actual_target_imports=True,not_a_final_immutable_code_freeze=True));print(json.dumps(dict(created=len(rows))))
