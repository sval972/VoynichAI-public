"""Preserve v1; correct timestamp comparison representation, not source facts."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
p=root/'tools/audit_LR120_trace.py';s=p.read_text()
old="def load(p):return json.loads((root/p).read_text(encoding='utf-8'))"
new=old+"\ndef stamp(s):\n    return datetime.strptime(s,'%Y-%m-%d %H:%M:%S UTC').replace(tzinfo=timezone.utc) if s.endswith(' UTC') else datetime.fromisoformat(s)"
assert s.count(old)==1
s=s.replace(old,new).replace("r['utc']<rec['utc']","stamp(r['utc'])<stamp(rec['utc'])").replace("choice['utc']<=opened['utc']","stamp(choice['utc'])<=stamp(opened['utc'])")
with (root/'tools/audit_LR120_trace_v2.py').open('x',encoding='utf-8') as f:f.write(s)
r=dict(utc=datetime.now(timezone.utc).isoformat(),failed_audit='tools/audit_LR120_trace.py',original_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
 failed_guard='logs/storage_resume_2026_10_03/LR120_final_audit_v1_guard.json',cause='Lexical comparison of ISO-T and managed UTC-space timestamps',
 correction='Parse both representations as timezone-aware datetime before comparison',source_records_or_results_changed=False,
 registration_guard_omission_not_repaired=True)
with (root/'logs/LR120_audit_v1_failure.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r))
