from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E939_io as io
from tools.E844_io import owned,WORKER
io.permit();t=owned([WORKER,'-I','-S','-B','-X','utf8','tools/E939_driver.py'],io.BASE+'/actual_controller',180);io.write(io.BASE+'/actual_controller_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout'];print('E939 originalrequest+metadata controller reaped; no paper or data.')
