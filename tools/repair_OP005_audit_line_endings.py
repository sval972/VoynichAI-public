from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
d=load('results/OP005/audit_v1_line_ending_failure.json')
assert d['receipt_hash']==d['crlf_hash'] and d['receipt_hash']!=d['lf_hash']
old=Path('tools/audit_OP005_http_entity.py');new=Path('tools/audit_OP005_http_entity_v2.py');assert not new.exists()
s=old.read_text(encoding='utf8')
before="serialized=(json.dumps(row['error_graph'],ensure_ascii=False,indent=2)+'\\n').encode()"
after="serialized=(json.dumps(row['error_graph'],ensure_ascii=False,indent=2)+'\\n').replace('\\n','\\r\\n').encode()"
# Above literals use double backslashes as source text; normalize once to the
# literal escapes present in the frozen Python file, never actual line breaks.
before=before.replace('\\\\','\\');after=after.replace('\\\\','\\')
assert s.count(before)==1,before
s=s.replace(before,after).replace("'OP005_output_freeze','OP005_audit_code_freeze']", "'OP005_output_freeze','OP005_audit_code_freeze','OP005_audit_code_v2_freeze']")
s=s.replace("out/'independent_audit.json'", "out/'independent_audit_v2.json'")
new.write_text(s,encoding='utf8')
dest=Path('data/metadata/OP005_audit_code_v2_freeze.json');assert not dest.exists()
paths=[new.as_posix(),'tools/repair_OP005_audit_line_endings.py','results/OP005/audit_v1_line_ending_failure.json',
       'logs/storage_resume_2026_10_03/OP005_INDEPENDENT_WIRE_ORACLE.log',
       'logs/storage_resume_2026_10_03/OP005_INDEPENDENT_WIRE_ORACLE_guard.json']
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},
    correction='Reconstruct actual Windows CRLF diagnostic JSON, not LF; no byte/status/tolerance changes',
    original_audit_preserved=True,producer_output_unchanged=True))
