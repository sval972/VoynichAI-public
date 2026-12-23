from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys,ast
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text(encoding='utf8'));sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
assert not (R/'results/E804/v1/run').exists() and not (R/'data/raw/external_methods/E804').exists()
q=read('results/E804/v1/qualification.json');assert q['status']=='PASS' and q['source_free'] and q['no_network'] and len(q['synthetic_function_pipeline_drivers'])==13 and q['actual_owned_process_cases']==['success','failure','timeout'] and q['full_2MiB_worker_cap_exercised']
g=read('logs/storage_resume_2026_10_03/E804_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
paths=[p.relative_to(R).as_posix() for p in R.glob('tools/*E804*.py')]
paths += ['tools/E803_contract.py','tools/E803_reference.py','tools/E803_io.py','tools/E781_contract.py','tools/E781_reference.py','src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py','results/OP005/v1/independent_audit_v2.json','data/metadata/E804_preregistration.json']
paths += [p.relative_to(R).as_posix() for p in (R/'results/E804/v1').rglob('*') if p.is_file()]
for tag in ['E804_registration_v1','E804_qualification_v1']:
 for suffix in ['.log','_guard.json']:paths.append('logs/storage_resume_2026_10_03/'+tag+suffix)
for p in paths:
 if p.endswith('.py'):ast.parse((R/p).read_text(encoding='utf8'),filename=p)
op=read('results/OP005/v1/independent_audit_v2.json');assert op['all_complete'] and op['all_entity_prefixes_exact'] and op['all_statuses_and_grid_coverage_exact'] and not op['strict_wire_validation_claimed']
runtime=Path(sys._base_executable)
out=dict(utc=datetime.now(timezone.utc).isoformat(),before_source=True,registration_commit='e8b2b392c',qualification_guard_tag='E804_qualification_v1',synthetic_process_driver_limits_disclosed=True,source_pipeline_uses_real_owned_children=True,bindings={p:sha(p) for p in sorted(set(paths))},runtime_files=[dict(path=str(runtime),sha256=hashlib.sha256(runtime.read_bytes()).hexdigest())],python_version=sys.version,OP005_strict_wire_claim=False)
with (R/'data/metadata/E804_code_freeze.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print(json.dumps(dict(before_source=True,bindings=len(out['bindings']),qualification_controls=q['case_count'],synthetic_function_drivers=13,actual_owned_process_cases=3)))
