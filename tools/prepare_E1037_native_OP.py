from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
before={};after={}
for old,new in [('tools/E1016_native.py','tools/E1037_native.py'),('tools/E1016_native_probe.py','tools/E1037_native_probe.py')]:
 before[old]=sha(old);s=(R/old).read_text().replace('E1016','E1037');(R/new).open('x',encoding='utf8',newline='\n').write(s);after[new]=sha(new)
assert all(sha(p)==h for p,h in before.items());write('data/metadata/E1037_native_preparation.json',dict(utc=now(),old_sources_unchanged=before,new_bindings=after,namespace_only=True,no_actual_payload_open=True))
print('E1037 exact namespace native helper prepared; old files unchanged.')
