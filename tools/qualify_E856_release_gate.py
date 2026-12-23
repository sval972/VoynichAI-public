from pathlib import Path
import sys,json,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E856_io as io,E855_contract as old,E856_contract as new
from tools.E856_runtime_identity import validate as runtime_validate
from tools.E856_release_gate_contract import validate as gate_validate
OUT=io.BASE+'/qualification/release_gate';io.local(OUT).mkdir();cases=[];identities=[]
for name,exe in [('BASE',io.WORKER),('BUNDLED',io.BUNDLED)]:
 path=OUT+'/'+name+'_identity.json';s=io.owned([exe,'-X','utf8','tools/E856_runtime_identity_worker.py',path],OUT+'/'+name,30);io.write(OUT+'/'+name+'_terminal.json',s);assert s['returncode']==0 and s['child_ended'] and not s['timeout'];v=io.read(path);runtime_validate(v);identities.append(v);cases.append('actual-runtime-identity-'+name)
base=identities[0];j=next(m for m in base['modules'] if m['name']=='_json');assert j['file']is None and j['origin']=='built-in' and j['builtin_or_frozen_without_file'];cases.append('actual-BASE-builtin_json-no-invented-file')
for label,change in [('unbackedbuiltin',lambda v:v['selected_runtime_files'].clear()),('badnonfileorigin',lambda v:next(m for m in v['modules'] if m['name']=='_json').update(origin='imaginary')),('fakebuiltinfile',lambda v:next(m for m in v['modules'] if m['name']=='_json').update(file='imaginary')),('moduleorder',lambda v:v['modules'].reverse())]:
 bad=copy.deepcopy(base);change(bad)
 try:runtime_validate(bad)
 except ValueError:cases.append('runtime-refuse-'+label)
 else:raise AssertionError(label)
good=dict(freeze_exists=True,freeze_guard_returncode=0,freeze_guard_storage_events=[],freeze_guard_stop_reason=None,freeze_sha256='0'*64,committed_freeze_sha256='0'*64,all_bindings_and_module_identities_verified=True,freeze_guard_finished_before_gate=True,run_absent=True,permit_absent=True);assert gate_validate(good);cases.append('synthetic-verified-release-positive')
for key,value in [('freeze_exists',False),('freeze_guard_returncode',1),('freeze_guard_returncode',False),('freeze_guard_storage_events',['SIMULATED_STORAGE_EVENT']),('freeze_guard_stop_reason','SIMULATED_STOP'),('committed_freeze_sha256','1'*64),('all_bindings_and_module_identities_verified',False),('freeze_guard_finished_before_gate',False),('run_absent',False),('permit_absent',False)]:
 bad={**good,key:value}
 try:gate_validate(bad)
 except ValueError:cases.append('gate-refuse-'+key+repr(value))
 else:raise AssertionError(key)
bundle=io.read(io.BASE+'/qualification/synthetic_bundle.json');assert old.compile(bundle)==new.compile(bundle) and old.canonical_hash(old.compile(bundle))==new.canonical_hash(new.compile(bundle));cases.append('scientific-design-identical-to-originalE855')
for p in ['data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json']:assert not io.local(p).exists()
io.write(OUT+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,actual_module_identities=identities,original_E855_absent_artifacts_not_backfilled=True,no_actual_E856_launch_permit_or_source_workers=True));print(json.dumps(dict(status='PASS',checks=len(cases))))
