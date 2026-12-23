from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
t=Path('tools/audit_E742_paper.py').read_text(encoding='utf8');old="assert sorted(int(r['id'][1:]) for r in allclaims)==list(range(1,1252)) and len({r['label'] for r in new})==47";new="assert len({r['id'] for r in allclaims})==1251 and [r['id'] for r in new]==['C'+str(i) for i in range(1205,1252)] and len({r['label'] for r in new})==47";assert t.count(old)==1;t=t.replace(old,new)
t=t.replace("'output_freeze','audit_code_freeze']","'output_freeze','audit_code_freeze','audit_code_freeze_v2']");t=t.replace("fresh_all_historical_source_byte_check=False)","fresh_all_historical_source_byte_check=False,v1_identifier_coercion_failure_preserved=True)")
p=Path('tools/audit_E742_paper_v2.py');assert not p.exists();p.write_text(t,encoding='utf8');paths=[p.as_posix(),'tools/prepare_E742_audit_v2.py','logs/E742_audit_v1_identifier_failure.md'];p=Path('data/metadata/E742_audit_code_freeze_v2.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),repair='Literal inherited claim ID identity, not integer coercion',bindings={q:sha(q) for q in paths}))
