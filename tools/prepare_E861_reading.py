from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E861_io as io
from tools.E861_reader import text
io.verify();a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'
for p,h in a['bindings'].items():assert io.sha(p)==h,p
base=io.BASE+'/reading';io.local(base).mkdir();s=text(a);io.local(base+'/projection.txt').open('xb').write(s.encode('ascii'));io.write(base+'/intent.json',dict(utc=io.now(),projection_sha256=io.sha(base+'/projection.txt'),scalars=len(s),selected_synthetic_CPU_only_no_model_or_native=True,original_attempt_only=True));print('CPU summary prepared, not displayed')
