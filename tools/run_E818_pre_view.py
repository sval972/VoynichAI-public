from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E818_io as io
io.verify();x=io.owned([io.BUNDLED,'-X','utf8','tools/audit_E818.py','--pre-view'],io.BASE+'/pre_view',30);io.write(io.BASE+'/pre_view_supervisor.json',x);assert x['child_ended'] and not x['timeout'] and x['returncode']==0;assert all(x[k+'_raw']['bytes']<8192 for k in ['stdout','stderr']);print(x['stdout'])
