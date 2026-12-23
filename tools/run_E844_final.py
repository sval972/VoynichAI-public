from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E844_io as io
io.verify();s=io.owned([io.WORKER,'-X','utf8','tools/audit_E844.py'],io.BASE+'/final_child',60);io.write(io.BASE+'/final_supervisor.json',s);assert s['child_ended'] and not s['timeout'] and s['returncode']==0,s['stderr'];print(s['stdout'])
