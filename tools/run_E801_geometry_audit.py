from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E801_io as io
io.verify();x=io.owned([io.BUNDLED,'-X','utf8','tools/audit_E801.py','--geometry'],io.BASE+'/geometry_audit_child',60);io.write(io.BASE+'/geometry_audit_supervisor.json',x);assert x['child_ended'] and not x['timeout'] and x['returncode']==0
print(x['stdout'])
