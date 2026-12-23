from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
assert read('data/metadata/E948_preregistration.json')['before_implementation_or_exhaustive_run']
names=['E930_io.py','E930_control_worker.py','issue_E930_launch_permit.py','E930_outer.py']
for name in names:
 s=(R/'tools'/name).read_text().replace('E930','E948').replace('before_actual_3x3_energy_enumeration','before_actual_component_interval_enumeration').replace('before actual enumeration','before actual component enumeration')
 if name=='E930_outer.py':s=s.replace('timeout=60','timeout=180')
 ast.parse(s);(R/'tools'/name.replace('E930','E948')).open('xb').write(s.encode())
write('data/metadata/E948_workflow_lineage.json',dict(utc=now(),old_versions_preserved=True,old_bindings={f'tools/{p}':sha(f'tools/{p}')for p in names},no_source_or_native_access=True))
print('E948 separate owned-process/permit/controller workflow prepared; no exhaustive run.')
