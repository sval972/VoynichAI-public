from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import LR155_io as io
from tools.LR155_reader import text
io.verify();a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'
for p,h in a['bindings'].items():assert io.sha(p)==h,p
i=int(sys.argv[1]);assert i in [0,1]
if i:assert io.read(io.BASE+'/reading/00/return.json')['status']=='COMPLETE'
assert a['analyses'][i]['ready'];base=io.BASE+f'/reading/{i:02}';io.local(base).mkdir(parents=True,exist_ok=False);body=io.local(io.BASE+f'/run/document_{i:02}.txt').read_bytes();s=text(body,a['analyses'][i]['projection'],i);io.local(base+'/display.txt').open('xb').write(s.encode('utf8'));io.write(base+'/intent.json',dict(utc=io.now(),document_index=i,display_path=base+'/display.txt',display_sha256=io.sha(base+'/display.txt'),scalars=len(s),original_attempt_only=True));print('Bounded plaintext prepared; not yet displayed')
