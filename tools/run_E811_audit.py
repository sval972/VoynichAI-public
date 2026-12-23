from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E811_io as io
io.verify();x=io.owned([io.BUNDLED,'-X','utf8','tools/audit_E811.py'],io.BASE+'/audit',30);io.write(io.BASE+'/audit_supervisor.json',x);assert x['child_ended'] and x['returncode']==0 and not x['timeout'];print(x['stdout'])
