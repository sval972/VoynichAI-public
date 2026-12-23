from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
failure=read('data/metadata/E862_source_free_failure_v1.json')
for row in failure['original_code_and_guards_preserved']:assert sha(row['preserved'])==row['preserved_SHA256']
source='tools/qualify_E862.py';dest='tools/qualify_E862_v2.py';s=(R/source).read_text(encoding='utf8').replace("OUT=io.BASE+'/qualification'","OUT=io.BASE+'/qualification/v2'").replace("io.BASE+'/qualification.json'","io.BASE+'/qualification_v2.json'");(R/dest).open('xb').write(s.encode())
for p in (R/'tools').glob('*E862*.py'):ast.parse(p.read_text(encoding='utf8'),filename=str(p))
write('data/metadata/E862_qualification_v2_build.json',dict(utc=now(),source=source,source_SHA256=sha(source),destination=dest,destination_SHA256=sha(dest),changes=['dictionary syntax corrected after original preservation','exclusive v2 fixture/result paths','all active E862 tools syntax-checked before qualification'],no_actual_source_metadata_parse=True));print('Prospective corrected v2 qualification built')
