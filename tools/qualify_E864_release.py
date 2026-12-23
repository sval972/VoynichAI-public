from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E864_io as io
from tools.E864_release_gate_contract import validate
out=io.BASE+'/qualification/release';io.local(out).mkdir();good=dict(freeze_exists=True,freeze_guard_returncode=0,freeze_guard_storage_events=[],freeze_guard_stop_reason=None,freeze_sha256='a'*64,committed_freeze_sha256='a'*64,all_bindings_and_module_identities_verified=True,freeze_guard_finished_before_gate=True,run_absent=True,permit_absent=True);validate(good);cases=['good']
for key,value in [('freeze_exists',False),('freeze_guard_returncode',1),('freeze_guard_storage_events',[154]),('freeze_guard_stop_reason','STOP'),('committed_freeze_sha256','b'*64),('all_bindings_and_module_identities_verified',False),('freeze_guard_finished_before_gate',False),('run_absent',False),('permit_absent',False)]:
 try:validate({**good,key:value})
 except ValueError:cases.append(key)
 else:raise AssertionError(key)
io.write(out+'/qualification.json',dict(status='PASS',source_free=True,case_count=len(cases),cases=cases,no_actual_source_semantic_parse=True));print(json.dumps(dict(status='PASS',cases=len(cases))))
