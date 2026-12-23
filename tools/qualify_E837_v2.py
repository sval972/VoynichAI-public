from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E837_io as io
io.local(io.BASE+'/qualification_v2').mkdir(parents=True,exist_ok=False)
x=io.owned([io.BUNDLED,'-X','utf8','tools/qualify_E837_driver_v2.py'],io.BASE+'/qualification_v2/driver',120)
io.write(io.BASE+'/qualification_v2/driver_supervisor.json',x)
assert x['child_ended'] and not x['timeout'] and x['returncode']==0,x['stderr']
print(x['stdout'])
