from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
t=Path('tools/audit_E738_corridor_docs.py').read_text(encoding='utf8')
old="+'\\n').encode('utf8')";assert t.count(old)==1;t=t.replace(old,"+'\\n').encode('utf8').replace(bytes([10]),bytes([13,10]))")
t=t.replace("'document_freeze','audit_code_freeze']","'document_freeze','audit_code_freeze','audit_code_freeze_v2']")
t=t.replace("shared_zlib_primitive=True,","shared_zlib_primitive=True,numbered_derivative_line_endings='WINDOWS_CRLF',v1_LF_assumption_failure_preserved=True,")
p=Path('tools/audit_E738_corridor_docs_v2.py');assert not p.exists();p.write_text(t,encoding='utf8')
paths=[p.as_posix(),'tools/prepare_E738_audit_v2.py','logs/E738_audit_v1_newline_failure.md'];p=Path('data/metadata/E738_audit_code_freeze_v2.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q) for q in paths},repair='Numbered derivative CRLF verification only, raw source unchanged'))
