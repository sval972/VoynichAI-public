from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E800_io as io
io.local('results/E800/v1/qualification_v2').mkdir(parents=True,exist_ok=False)
x=io.owned([io.BUNDLED,'-X','utf8','tools/qualify_E800_driver_v2.py'],'results/E800/v1/qualification_v2/driver',120);io.write('results/E800/v1/qualification_v2/driver_supervisor.json',x)
assert x['child_ended'] and not x['timeout'] and x['returncode']==0
print(x['stdout'])
