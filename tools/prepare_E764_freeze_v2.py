from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,ast
root=Path(__file__).resolve().parents[1]
q=json.loads((root/'results/E764/v1/independent_control_qualification.json').read_text());assert q['status']=='PASS' and q['source_free_controls']==14
old=root/'tools/audit_E764_final.py';a=old.read_text().replace('E764_code_freeze_v1','E764_code_freeze_v2')
a=a.replace("'E764_audit_controls_v2','E764_code_freeze_v2'","'E764_audit_controls_v2','E764_test_quarantine_v1','E764_freeze_repair_v1','E764_code_freeze_v2'")
needle="tags=summary['request_attempt_tags']"
extra="ff=load('logs/storage_resume_2026_10_03/E764_code_freeze_v1_guard.json');assert ff['worker_returncode']==1 and not ff['stop_reason'] and not ff['storage_events']\nqt=load('logs/E764_failed_test_quarantine.json');assert sha(qt['preserved_path'])==qt['sha256']==load('results/E764/v1/scientific_qualification.json')['bindings'][qt['old_path']]\n"
assert a.count(needle)==1;a=a.replace(needle,extra+needle)
ast.parse(a)
with (root/'tools/audit_E764_final_v2.py').open('x',encoding='utf-8') as out:out.write(a)
f=(root/'tools/freeze_E764_code.py').read_text().replace('independent_control_qualification_v2.json','independent_control_qualification.json')
f=f.replace("'tools/audit_E764_final.py'","'tools/audit_E764_final.py','tools/audit_E764_final_v2.py'").replace("'tools/freeze_E764_code.py'","'tools/freeze_E764_code.py','tools/freeze_E764_code_v2.py','tools/prepare_E764_freeze_v2.py'")
ast.parse(f)
with (root/'tools/freeze_E764_code_v2.py').open('x',encoding='utf-8') as out:out.write(f)
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_GET=True,failed_freezer='tools/freeze_E764_code.py',
 reason='Freezer expected independent_control_qualification_v2.json; passing v2 qualifier wrote original receipt filename, exclusively, after v1 failed before any output',
 qualified_receipt='results/E764/v1/independent_control_qualification.json',qualified_receipt_sha256=hashlib.sha256((root/'results/E764/v1/independent_control_qualification.json').read_bytes()).hexdigest(),
 source_route_predicates_or_tests_changed=False,old_freezer_audit_versions_and_failed_guard_preserved=True,
 new_auditor_change='Guard-version references and failed-test relocation proof only; identity/route policy unchanged')
with (root/'logs/E764_freeze_v1_failure.json').open('x',encoding='utf-8') as out:json.dump(r,out,indent=2);out.write('\n')
print(json.dumps(r))
