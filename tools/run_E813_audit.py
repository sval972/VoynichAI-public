from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E813_io as io
io.verify();x=io.owned([io.BUNDLED,'-X','utf8','tools/audit_E813.py'],io.BASE+'/audit',30);io.write(io.BASE+'/audit_supervisor.json',x);assert x['child_ended'] and x['returncode']==0 and not x['timeout'];assert all(x[k+'_raw']['bytes']<8192 for k in ['stdout','stderr']);print(x['stdout'])
