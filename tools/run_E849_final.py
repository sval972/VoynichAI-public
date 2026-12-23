from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E849_io as io
io.verify();x=io.owned([io.WORKER,'-X','utf8','tools/audit_E849.py'],io.BASE+'/final_child',60);io.write(io.BASE+'/final_supervisor.json',x);assert x['child_ended'] and x['returncode']==0 and not x['timeout'],x['stderr'];print(x['stdout'])
