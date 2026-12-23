from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E943_io as io
io.permit();t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/E943_driver.py'],io.BASE+'/actual_controller',120);io.write(io.BASE+'/actual_controller_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout'];print('E943 local outline controller reaped; no network or render.')
