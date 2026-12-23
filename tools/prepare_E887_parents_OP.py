from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E887_io as io
from tools.E887_preflight import prepare
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
io.preserve_E884();assert not (R/'cache/E887').exists() and not io.local('data/metadata/E887_code_freeze.json').exists()
value=prepare(io.BASE+'/run',io.RAW);io.write('data/metadata/E887_parent_preparation.json',dict(utc=io.now(),before_freeze_or_requests=True,value=value,E884_run_empty_rawscope_and_missing_originals_preserved=True));print(json.dumps(dict(status='PARENTS_READY_SCOPES_ABSENT',created=value['created_parent_endpoints'])))
