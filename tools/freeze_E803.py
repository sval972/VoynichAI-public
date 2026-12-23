from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys,ast
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text(encoding='utf8'));sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
assert not (R/'results/E803/v1/run').exists() and not (R/'data/raw/external_methods/E803').exists()
q=read('results/E803/v1/qualification_v2.json');assert q['status']=='PASS' and q['source_free'] and q['no_network'] and len(q['synthetic_function_pipeline_drivers'])==13 and q['actual_owned_process_cases']==['success','failure','timeout'] and q['full_2MiB_worker_cap_exercised'] and q['separate_negative_final_branches_executed']
for tag,rc in [('E803_qualification_v1',1),('E803_qualification_v2',0)]:
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==rc and not g['storage_events'] and not g['stop_reason']
paths=[p.relative_to(R).as_posix() for p in R.glob('tools/*E803*.py')]
paths += ['tools/E781_contract.py','tools/E781_reference.py','tools/E800_io.py','src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py','results/OP005/v1/independent_audit_v2.json','data/metadata/E803_preregistration.json']
for folder in ['results/E803/v1','logs/code_archives/E803_before_qualification_v2']:
 paths += [p.relative_to(R).as_posix() for p in (R/folder).rglob('*') if p.is_file()]
for tag in ['E803_registration_v1','E803_qualification_v1','E803_qualification_v2']:
 for suffix in ['.log','_guard.json']:paths.append('logs/storage_resume_2026_10_03/'+tag+suffix)
for p in paths:
 if p.endswith('.py'):ast.parse((R/p).read_text(encoding='utf8'),filename=p)
runtime=Path(sys._base_executable);op=read('results/OP005/v1/independent_audit_v2.json');assert op['all_complete'] and op['all_entity_prefixes_exact'] and op['all_statuses_and_grid_coverage_exact'] and not op['strict_wire_validation_claimed']
out=dict(utc=datetime.now(timezone.utc).isoformat(),before_source=True,registration_commit='982541813',qualification_guard_tag='E803_qualification_v2',original_failed_qualification_preserved=True,synthetic_process_driver_limits_disclosed=True,source_pipeline_uses_real_owned_children=True,bindings={p:sha(p) for p in sorted(set(paths))},runtime_files=[dict(path=str(runtime),sha256=hashlib.sha256(runtime.read_bytes()).hexdigest())],python_version=sys.version,OP005_strict_wire_claim=False)
with (R/'data/metadata/E803_code_freeze.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print(json.dumps(dict(before_source=True,bindings=len(out['bindings']),qualification_controls=q['case_count'],synthetic_function_drivers=13,actual_owned_process_cases=3)))
