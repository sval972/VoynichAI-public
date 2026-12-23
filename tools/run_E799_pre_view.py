from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E799_io import *
verify();assert not local('results/E799/v1/pre_view_audit.json').exists()
x=owned([BUNDLED,'-X','utf8','tools/audit_E799.py'],'results/E799/v1/pre_view_child',120);write('results/E799/v1/pre_view_supervisor.json',x)
assert x['child_ended'] and not x['timeout'] and x['returncode']==0
print(x['stdout'])
