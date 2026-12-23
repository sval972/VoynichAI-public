from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];prefix=R/'cache/E887/reading_source_cache';assert not prefix.exists();prefix.mkdir(parents=True);sys.pycache_prefix=str(prefix);sys.path.insert(0,str(R))
from tools import E887_io as io
from tools.E887_reader import text
io.verify();a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'
for p,h in a['bindings'].items():assert io.sha(p)==h,p
base=io.BASE+'/reading';io.local(base).mkdir();s=text(a);io.local(base+'/projection.txt').open('xb').write(s.encode('ascii'));io.write(base+'/intent.json',dict(utc=io.now(),projection_sha256=io.sha(base+'/projection.txt'),scalars=len(s),derived_transport_byte_identity_only=True,no_tensor_contents_code_signedqueries_prompts_images_native=True,original_attempt_only=True));print('E887 original derived acquisition summary prepared, not displayed')
