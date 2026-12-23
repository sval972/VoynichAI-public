from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E936_io as io
io.permit();t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/E936_final_driver.py'],io.BASE+'/final_controller',60);io.write(io.BASE+'/final_controller_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout'];print('E936 originalobservationfinalcontroller terminal retained.')
