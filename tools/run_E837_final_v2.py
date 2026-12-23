from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E837_io as io
io.verify();x=io.owned([io.BUNDLED,'-X','utf8','tools/audit_E837_v2.py'],io.BASE+'/final_child',30)
io.write(io.BASE+'/final_supervisor.json',x)
assert x['child_ended'] and not x['timeout'] and x['returncode']==0,x['stderr']
print(x['stdout'])
