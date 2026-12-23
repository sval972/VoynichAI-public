from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import LR158_io as io
from tools.LR158_reader import text
io.verify();a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'
for p,h in a['bindings'].items():assert io.sha(p)==h,p
base=io.BASE+'/reading';io.local(base).mkdir(exist_ok=False);s=text(a);io.local(base+'/projection.txt').open('xb').write(s.encode('ascii'));io.write(base+'/intent_00.json',dict(utc=io.now(),projection_path=base+'/projection.txt',projection_sha256=io.sha(base+'/projection.txt'),scalars=len(s),original_attempt_only=True));print('LR158 bounded projection prepared, not yet displayed.')
