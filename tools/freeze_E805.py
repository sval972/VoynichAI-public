from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys,ast
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text(encoding='utf8'));sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
assert not (R/'results/E805/v1/admission').exists() and not (R/'data/raw/external_methods/E805').exists()
q=read('results/E805/v1/qualification.json');assert q['status']=='PASS' and q['source_free'] and q['no_network'] and len(q['synthetic_function_pipeline_drivers'])==16 and q['actual_owned_process_cases']==['success','failure','timeout'] and q['non200_64KiB_worker_cap_exercised'] and q['PDF_64MiB_worker_boundary_not_streamed']
f=read('results/E805/v1/preflight_v2/result.json');assert f['status']=='PASS' and f['source_free'] and f['no_network']
paths=[p.relative_to(R).as_posix() for p in R.glob('tools/*E805*.py')]
paths += ['tools/E784_contract.py','tools/E784_reference.py','tools/qualify_E799.py','results/E799/v1/qualification/source_free.pdf','src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py','results/OP005/v1/independent_audit_v2.json','data/metadata/E805_preregistration.json']
paths += [p.relative_to(R).as_posix() for p in (R/'results/E805/v1').rglob('*') if p.is_file()]
for tag in ['E805_registration_v1','E805_preflight_v1','E805_preflight_v2','E805_qualification_v1']:
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert not g['stop_reason'] and not g['storage_events'] and g['worker_returncode']==(1 if tag=='E805_preflight_v1' else 0)
 for suffix in ['.log','_guard.json']:paths.append('logs/storage_resume_2026_10_03/'+tag+suffix)
for p in paths:
 if p.endswith('.py'):ast.parse((R/p).read_text(encoding='utf8'),filename=p)
op=read('results/OP005/v1/independent_audit_v2.json');assert op['all_complete'] and op['all_entity_prefixes_exact'] and op['all_statuses_and_grid_coverage_exact'] and not op['strict_wire_validation_claimed']
out=dict(utc=datetime.now(timezone.utc).isoformat(),before_source=True,registration_commit='5382d3931',qualification_guard_tag='E805_qualification_v1',preflight_guard_tag='E805_preflight_v2',preserved_failed_preflight='E805_preflight_v1',synthetic_process_driver_limits_disclosed=True,source_pipeline_uses_real_owned_children=True,bindings={p:sha(p) for p in sorted(set(paths))},runtime_files=f['runtime_files'],python_version=sys.version,OP005_strict_wire_claim=False,PDF_64MiB_worker_boundary_not_streamed=True)
with (R/'data/metadata/E805_code_freeze.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print(json.dumps(dict(before_source=True,bindings=len(out['bindings']),qualification_controls=q['case_count'],synthetic_function_drivers=16,actual_owned_process_cases=3)))
