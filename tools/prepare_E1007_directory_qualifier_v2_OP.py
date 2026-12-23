from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
g='logs/storage_resume_2026_10_03/OP_E1007_directory_qualification_v1_guard.json';assert read(g)['worker_returncode']==1
p='tools/qualify_E1007_directory_OP.py';t=(R/p).read_text();old="a=check('unsafe',archive(['../a','/a','a\\\\b','a:b']));assert all(not r['safe_relative_path']for r in a['members'])";assert old in t
new="raw=archive(['../a','/a','a~b','a:b']);assert raw.count(b'a~b')==2;raw=raw.replace(b'a~b',b'a'+bytes([92])+b'b');a=check('unsafe',raw);assert all(not r['safe_relative_path']for r in a['members'])"
t=t.replace(old,new).replace("qualification/directory'","qualification/directory_v2'").replace('tools/qualify_E1007_directory_OP.py','tools/qualify_E1007_directory_OP_v2.py');ast.parse(t);out='tools/qualify_E1007_directory_OP_v2.py';(R/out).open('x',encoding='utf8',newline='\n').write(t)
write('data/metadata/E1007_directory_qualifier_v2_note.json',dict(utc=now(),reason='Windows zipfile fixture writer normalized a backslash name to a/b before either reader saw it. New owned fixture mutates both equal-length local/central names to literal backslash bytes; fresh root. Readers/protocol/limits unchanged; no actual source.',old_script_SHA256=sha(p),new_script_SHA256=sha(out),failed_guard_SHA256=sha(g),failed_log_SHA256=sha(g.replace('_guard.json','.log')),original_result_absent=not(R/'results/E1007/v1/directory_qualification.json').exists()))
