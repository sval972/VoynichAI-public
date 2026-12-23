from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
g=read('logs/storage_resume_2026_10_03/OP_E1006_metadata_qualification_v1_guard.json');assert g['worker_returncode']==1
old='tools/qualify_E1006_metadata_OP.py';t=(R/old).read_text();t=t.replace("qualification/metadata'","qualification/metadata_v2'").replace("('NUL',b'X\\0Y')","('embedded_zero',b'X\\0Y')").replace("'tools/qualify_E1006_metadata_OP.py'","'tools/qualify_E1006_metadata_OP_v2.py'");ast.parse(t)
new='tools/qualify_E1006_metadata_OP_v2.py';(R/new).open('x',encoding='utf8',newline='\n').write(t)
assert not (R/'results/E1006/v1/metadata_qualification.json').exists()
write('data/metadata/E1006_qualification_v2_note.json',dict(utc=now(),reason='Owned case directory NUL is a reserved Windows device; no actual source was requested. Fresh v2 fixture root and embedded_zero case name only; scientific decoders/limits/predictions unchanged.',old_script_SHA256=sha(old),new_script_SHA256=sha(new),original_guard_SHA256=sha('logs/storage_resume_2026_10_03/OP_E1006_metadata_qualification_v1_guard.json'),original_log_SHA256=sha('logs/storage_resume_2026_10_03/OP_E1006_metadata_qualification_v1.log'),original_result_absent=True))
