from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E813_io as io
io.local(io.BASE+'/qualification').mkdir(parents=True,exist_ok=False)
x=io.owned([io.BUNDLED,'-X','utf8','tools/qualify_E813_driver.py'],io.BASE+'/qualification/driver',120);io.write(io.BASE+'/qualification/driver_supervisor.json',x);assert x['child_ended'] and x['returncode']==0 and not x['timeout'];print(x['stdout'])
