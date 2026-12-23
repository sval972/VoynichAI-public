from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E998_preregistration.json')['bindings'].items():assert sha(p)==h,p
files=['E997_io.py','E997_runtime.py','E997_ledger_io.py','E997_driver.py','E997_actual_driver_entry.py','E997_worker.py','final_E997.py','E997_order.py','E997_release_batch.py','issue_E997_launch_permit.py','build_E997_OP.py','prepare_E997_owned_presentation_OP.py','prepare_E997_reading.py','record_E997_reading.py','prepare_E997_stage_manifest_OP.py','prepare_E997_release_order_OP.py','qualify_E997.py','qualify_E997_outer.py']
for name in files:
 target='tools/'+name.replace('E997','E998');s=(R/'tools'/name).read_text().replace('E997','E998')
 if name=='E997_worker.py':s=s.replace('from tools.E998_budget import Censored','from tools.E997_budget import Censored')
 ast.parse(s);(R/target).open('xb').write(s.encode())
write('data/metadata/E998_framework_preparation.json',dict(utc=now(),new_scope_framework_only=True,reused_fixed_budget_and_direct_DP_and_NFA_libraries=True,actual_old_macro_cache_and_control_not_decoded=True,initial_generated_bindings={('tools/'+n.replace('E997','E998')):sha('tools/'+n.replace('E997','E998'))for n in files}))
print('E998 scope framework prepared; unchanged qualified libraries and original cached inputs remain closed.')
