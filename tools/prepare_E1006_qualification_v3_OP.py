from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
g=read('logs/storage_resume_2026_10_03/OP_E1006_metadata_qualification_v2_guard.json');assert g['worker_returncode']==1
old='tools/qualify_E1006_metadata_OP_v2.py';t=(R/old).read_text().replace('qualification/metadata_v2','qualification/metadata_v3').replace("('size',24)","('size',25)").replace('tools/qualify_E1006_metadata_OP_v2.py','tools/qualify_E1006_metadata_OP_v3.py');ast.parse(t)
new='tools/qualify_E1006_metadata_OP_v3.py';(R/new).open('x',encoding='utf8',newline='\n').write(t)
write('data/metadata/E1006_qualification_v3_note.json',dict(utc=now(),reason='Owned base document is 24 bytes, so the v2 size=24 refusal fixture was actually valid. Fresh v3 root and size=25 fixture only; decoders/source/predictions unchanged. No actual request.',old_script_SHA256=sha(old),new_script_SHA256=sha(new),failed_guard_SHA256=sha('logs/storage_resume_2026_10_03/OP_E1006_metadata_qualification_v2_guard.json'),failed_log_SHA256=sha('logs/storage_resume_2026_10_03/OP_E1006_metadata_qualification_v2.log'),original_outputs_preserved=True))
