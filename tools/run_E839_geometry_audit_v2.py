from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E839_io_v2 as io
io.verify();x=io.owned([io.BUNDLED,'-X','utf8','tools/audit_E839_v2.py','--geometry'],io.BASE+'/geometry_audit_child',30);io.write(io.BASE+'/geometry_audit_supervisor.json',x);assert x['child_ended'] and not x['timeout'] and x['returncode']==0
print(x['stdout'])
