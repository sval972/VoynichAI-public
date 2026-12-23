from pathlib import Path
import sys,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E860_io as io
from tools.E860_runtime_identity import validate
from tools.E860_release_gate_contract import validate as gate
out=io.BASE+'/qualification/release';io.local(out).mkdir()
identities=[]
for label,runtime in [('producer',io.WORKER),('reference',io.BUNDLED)]:
 path=out+'/'+label+'.json';s=io.owned([runtime,'-X','utf8','tools/E860_runtime_identity_worker.py',path],out+'/'+label+'_child',15);io.write(out+'/'+label+'_terminal.json',s);assert s['child_ended'] and not s['timeout'] and s['returncode']==0,s['stderr'];v=io.read(path);validate(v);identities.append(v)
state=dict(freeze_exists=True,freeze_guard_returncode=0,freeze_guard_storage_events=[],freeze_guard_stop_reason=None,freeze_sha256='a'*64,committed_freeze_sha256='a'*64,all_bindings_and_module_identities_verified=True,freeze_guard_finished_before_gate=True,run_absent=True,permit_absent=True)
gate(state);cases=['good']
for k,bad in [('freeze_exists',False),('freeze_guard_returncode',1),('freeze_guard_storage_events',[154]),('freeze_guard_stop_reason','STOP'),('committed_freeze_sha256','b'*64),('all_bindings_and_module_identities_verified',False),('freeze_guard_finished_before_gate',False),('run_absent',False),('permit_absent',False)]:
 v=copy.deepcopy(state);v[k]=bad
 try:gate(v)
 except (ValueError,AssertionError):cases.append(k)
 else:raise AssertionError(k)
for p in ['data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json']:assert not io.local(p).exists()
io.write(out+'/qualification.json',dict(status='PASS',source_free=True,case_count=len(cases),cases=cases,actual_module_identities=identities,original_E855_absent_artifacts_not_backfilled=True));print(json.dumps(dict(status='PASS',cases=len(cases),runtimes=len(identities))))
