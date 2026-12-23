from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E850_io as io
from tools.E850_reader import text
io.verify();a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'
for p,h in a['bindings'].items():assert io.sha(p)==h,p
base=io.BASE+'/reading';io.local(base).mkdir(exist_ok=False);s=text(a);io.local(base+'/projection.txt').open('xb').write(s.encode('ascii'));io.write(base+'/intent.json',dict(utc=io.now(),projection_sha256=io.sha(base+'/projection.txt'),scalars=len(s),metadata_only_no_document_body_or_pixels=True,original_attempt_only=True));print('Byte-identity metadata projection prepared, not displayed')
