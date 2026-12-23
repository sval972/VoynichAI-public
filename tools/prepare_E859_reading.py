from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E859_io as io
from tools.E859_reader import text
io.verify();a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['P1']=='FIXED_SIX_MODULE_BYTES_SYNTAX_AND_LOCATORS'
for p,h in a['bindings'].items():assert io.sha(p)==h,p
root=io.BASE+'/reading';io.local(root).mkdir()
for index,module in enumerate(a['projection']):
 base=root+'/module_'+str(index);io.local(base).mkdir();s=text(module);io.local(base+'/projection.txt').open('xb').write(s.encode('utf8'));io.write(base+'/intent.json',dict(utc=io.now(),module_index=index,path=module['path'],projection_sha256=io.sha(base+'/projection.txt'),scalars=len(s),raw_module_SHA256=module['SHA256'],original_attempt_only=True))
print('Six fixed source projections prepared, not displayed')
