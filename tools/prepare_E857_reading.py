from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E857_io as io
from tools.E857_reader import text
io.verify();a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'
for p,h in a['bindings'].items():assert io.sha(p)==h,p
base=io.BASE+'/reading';io.local(base).mkdir();s=text(a);io.local(base+'/projection.txt').open('xb').write(s.encode('ascii'));io.write(base+'/intent.json',dict(utc=io.now(),projection_sha256=io.sha(base+'/projection.txt'),scalars=len(s),metadata_only_no_pixel_or_model=True,original_attempt_only=True));print('E857 metadata projection prepared, not displayed')
