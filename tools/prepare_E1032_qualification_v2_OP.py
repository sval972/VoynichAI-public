from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
assert read('logs/storage_resume_2026_10_03/OP_E1032_qualification_v1_guard.json')['worker_returncode']==1 and not(R/'results/E1032/v1/raw').exists() and not(R/'data/metadata/E1032_code_freeze.json').exists()
old='tools/qualify_E1032.py';h=sha(old);s=(R/old).read_text().replace("qualification/v1'","qualification/v2'").replace("E1032_qualification.json'","E1032_qualification_v2.json'")
needle="struct.pack_into('<I',raw,cd+38,0o120777<<16);";assert needle in s;s=s.replace(needle,"raw[cd+5]=3;struct.pack_into('<I',raw,cd+38,0o120777<<16);")
ast.parse(s);new='tools/qualify_E1032_v2.py';(R/new).open('x',encoding='utf8',newline='\n').write(s);assert sha(old)==h
write('data/metadata/E1032_qualification_v1_failure_note.json',dict(utc=now(),status='OWNED_FIXTURE_PLATFORM_ERROR',original_guard_SHA256=sha('logs/storage_resume_2026_10_03/OP_E1032_qualification_v1_guard.json'),original_qualifier_unchanged_SHA256=h,new_qualifier=new,new_qualifier_SHA256=sha(new),failed_case='directory_symlink_refuses_file_eligibility',cause='Fixture changed external Unix-style mode bits but left the central create_system field at its Windows-generated value0. The directory readers correctly interpret Unix file-type bits only when create_system=3.',correction='New v2 owned fixture explicitly marks Unix create_system=3 before expecting symlink interpretation; same readers/model, fresh root, no actual source result or forecast change.',original_owned_captures_and_failure_preserved=True,no_actual_bundle_request_freeze_or_launch=True))
print('E1032 original qualifier/failed owned captures preserved; new v2 explicit Unix symlink fixture prepared, no source request.')
