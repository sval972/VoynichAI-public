from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E839_io_v3 as io
io.local(io.BASE+'/qualification_v3').mkdir(parents=True,exist_ok=False)
x=io.owned([io.BUNDLED,'-X','utf8','tools/qualify_E839_driver_v3.py'],io.BASE+'/qualification_v3/driver',120);io.write(io.BASE+'/qualification_v3/driver_supervisor.json',x);assert x['child_ended'] and not x['timeout'] and x['returncode']==0
print(x['stdout'])
