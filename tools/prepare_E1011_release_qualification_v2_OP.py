from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
old=(R/'tools/qualify_E1011_release.py').read_text();new=old.replace("'/qualification/release_v1'","'/qualification/release_v2'").replace("'data/metadata/E1011_release_qualification.json'","'data/metadata/E1011_release_qualification_v2.json'").replace("'tools/qualify_E1011_release.py','data/metadata/E1011_qualification.json'","'tools/qualify_E1011_release_v2.py','data/metadata/E1011_qualification.json'");assert new!=old
(R/'tools/qualify_E1011_release_v2.py').open('x',encoding='utf8',newline='\n').write(new)
write('data/metadata/E1011_release_qualification_v2_preparation.json',dict(utc=now(),reason='Freeze housekeeping excludes its own not-yet-complete live log and now explicitly requires release qualification. Scientific parsers/protocol unchanged, source parses0; prior release qualification PASS retained with its original lifecycle binding.',original_release_qualification_SHA256=sha('data/metadata/E1011_release_qualification.json'),new_lifecycle_SHA256=sha('tools/E1011_lifecycle.py')))
print('Fresh release qualification prepared after freeze-only housekeeping change.')
