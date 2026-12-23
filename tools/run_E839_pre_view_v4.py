from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E839_io_v3 as io
io.verify();x=io.owned([io.BUNDLED,'-X','utf8','tools/audit_E839_v4.py','--pre-view'],io.BASE+'/pre_view_child',30);io.write(io.BASE+'/pre_view_supervisor.json',x);assert x['child_ended'] and not x['timeout'] and x['returncode']==0
print(x['stdout'])
