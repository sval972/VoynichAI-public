from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E799_io import *
verify();x=owned([BUNDLED,'-X','utf8','tools/audit_E799.py','--final'],'results/E799/v1/final_child',120);write('results/E799/v1/final_supervisor.json',x)
assert x['child_ended'] and not x['timeout'] and x['returncode']==0
print(x['stdout'])
