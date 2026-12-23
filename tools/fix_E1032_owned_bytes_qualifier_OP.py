from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
assert not(R/'results/E1032/v1/qualification/v1').exists() and not(R/'results/E1032/v1/raw').exists()
p=R/'tools/qualify_E1032.py';before=sha(p.relative_to(R));s=p.read_text();assert s.count('GOOD.encode()')==2;p.write_text(s.replace('GOOD.encode()','GOOD'),encoding='utf8',newline='\n')
write('data/metadata/E1032_owned_bytes_qualification_preparation_note.json',dict(utc=now(),before_first_main_qualification=True,source_request_started=False,before_SHA256=before,after_SHA256=sha(p.relative_to(R)),reason='The new owned fixture is already ZIP bytes, unlike the previous HTML string. Length controls use len(GOOD) directly. Prior functions.exec patch was rejected by its JavaScript parser before any tool or child action; no failed source/qualification stage exists from it.'))
print('E1032 owned ZIP-byte length fixtures corrected before first main qualification; no actual source request.')
