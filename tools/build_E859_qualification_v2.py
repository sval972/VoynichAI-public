from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
v=read('data/metadata/E859_source_free_failure_v1.json')
for row in v['original_code_and_guard_preserved']:assert sha(row['preserved'])==row['preserved_SHA256']
src='tools/qualify_E859.py';dest='tools/qualify_E859_v2.py';s=(R/src).read_text(encoding='utf8').replace("OUT=io.BASE+'/qualification';io.local(OUT).mkdir(parents=True)","OUT=io.BASE+'/qualification/v2';io.local(OUT).mkdir(parents=True)").replace("data=make(altered)","data=make(altered,compression=zipfile.ZIP_STORED)").replace("io.BASE+'/qualification.json'","io.BASE+'/qualification_v2.json'")
(R/dest).open('xb').write(s.encode());write('data/metadata/E859_qualification_v2_build.json',dict(utc=now(),source=src,source_SHA256=sha(src),destination=dest,destination_SHA256=sha(dest),source_free_changes=['reference typo corrected after snapshot','exclusive v2 fixture/output paths','stored large negative fixtures avoid unrelated prior ZIP ratio refusal'],no_actual_source_reads=True));print('Prospective v2 qualification driver built')
