from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import LR162_io as io
io.verify();s=io.owned([io.WORKER,'-X','utf8','tools/audit_LR162.py'],io.BASE+'/final_child',120);io.write(io.BASE+'/final_supervisor.json',s);assert s['child_ended'] and s['returncode']==0 and not s['timeout'],s['stderr'];print(s['stdout'])
