from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
p=R/'tools/qualify_E1011.py';old=p.read_text();new=old.replace("Q=io.BASE+'/qualification/v1'","Q=io.BASE+'/qualification/v2'").replace("b'1e+'+b'0'*125,'token_bytes'","b'1e+'+b'0'*126,'token_bytes'").replace("b'1e+'+b'0'*124,[1,1]","b'1e+'+b'0'*125,[1,1]").replace("'tools/qualify_E1011.py','tools/E1010_process_tree_v2.py'","'tools/qualify_E1011.py','tools/qualify_E1011_v2.py','tools/E1010_process_tree_v2.py'")
assert new!=old
(R/'tools/qualify_E1011_v2.py').open('x',encoding='utf8',newline='\n').write(new)
write('data/metadata/E1011_qualification_v2_preparation.json',dict(utc=now(),reason='Owned v1 fixture called a128-byte token over128; corrected to129 and exact128 boundary; parsers/protocol unchanged; actual source parses0',preserved={s:sha(s) for s in ['tools/qualify_E1011.py','logs/storage_resume_2026_10_03/OP_E1011_qualification_v1.log','logs/storage_resume_2026_10_03/OP_E1011_qualification_v1_guard.json']},new_script_SHA256=sha('tools/qualify_E1011_v2.py')))
print('Prospective E1011 owned fixture v2 prepared; originals preserved.')
