from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E874_io as io
from tools.E874_reader import text
# The unexecuted generated v1 template retains E871's lexical-only intent flag.
# Use this explicit current-payload summary preparer; preserve the template.
io.verify();a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'
for p,h in a['bindings'].items():assert io.sha(p)==h,p
base=io.BASE+'/reading';io.local(base).mkdir();s=text(a);io.local(base+'/projection.txt').open('xb').write(s.encode('ascii'));io.write(base+'/intent.json',dict(utc=io.now(),projection_sha256=io.sha(base+'/projection.txt'),scalars=len(s),derived_current_noncache_payload_summary_only=True,no_source_header_or_payload_body_display=True,original_attempt_only=True));print('E874 derived current-payload summary prepared, not displayed')
