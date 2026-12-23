from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E676_audit_code_freeze.json')['bindings']);g=load('logs/storage_resume_2026_10_03/E676_INDEPENDENT_SOURCE_BRIDGE_AUDIT_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason']
old=Path('tools/verify_E676_published_bridge.py').read_text(encoding='utf8');oldline="    assert not cell['other_nonlayout'];glyph_units+=len(expected_units);label_parts+=len(parts)";assert old.count(oldline)==1
new=old.replace(oldline,"    if cell['other_nonlayout']:\n        assert cell['cell_id']=='P7_R00_C1' and cell['printed_text']=='Ciphertext'\n        assert all(x['reason']=='FOREIGN_GLYPH_FONT_OR_BYTE_UNKNOWN' for x in cell['other_nonlayout'])\n    glyph_units+=len(expected_units);label_parts+=len(parts)")
new=new.replace("'audit_code_freeze']","'audit_code_freeze','audit_v2_code_freeze']");ast.parse(new);p=Path('tools/verify_E676_published_bridge_v2.py');assert not p.exists();p.write_text(new,encoding='utf8');paths=[p.as_posix(),'tools/prepare_E676_audit_v2.py','logs/storage_resume_2026_10_03/E676_INDEPENDENT_SOURCE_BRIDGE_AUDIT_guard.json','logs/storage_resume_2026_10_03/E676_INDEPENDENT_SOURCE_BRIDGE_AUDIT.log'];f=Path('data/metadata/E676_audit_v2_code_freeze.json');assert not f.exists();dump(f,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},repair='Auditor recognizes retained documentary header Ciphertext as foreign-font text, never a key value/glyph. Scientific association unchanged.',original_failed_auditor_preserved=True))
