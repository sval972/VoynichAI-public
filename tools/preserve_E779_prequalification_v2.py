from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,shutil
R=Path(__file__).resolve().parents[1]
paths=['tools/E779_html_policy.py','tools/E779_html_reference.py','tools/qualify_E779_code.py','tools/freeze_E779_code.py','tools/run_E779_pipeline.py','tools/audit_E779_entity.py','tools/inspect_E779_metadata.py','tools/audit_E779_final.py']
out=R/'results/E779/prequalification_v2';out.mkdir(parents=True,exist_ok=False);bindings={}
for p in paths:
    dest=out/Path(p).name;shutil.copyfile(R/p,dest);bindings[dest.relative_to(R).as_posix()]=hashlib.sha256(dest.read_bytes()).hexdigest()
for p in ['logs/storage_resume_2026_10_03/E779_qualification_v2.log','logs/storage_resume_2026_10_03/E779_qualification_v2_guard.json','tools/preserve_E779_prequalification_v2.py']:bindings[p]=hashlib.sha256((R/p).read_bytes()).hexdigest()
g=json.loads((R/'logs/storage_resume_2026_10_03/E779_qualification_v2_guard.json').read_text());assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason']
assert not (R/'data/raw/external_methods/E779').exists() and not (R/'data/metadata/E779_code_freeze.json').exists()
v=dict(utc=datetime.now(timezone.utc).isoformat(),failed_attempt=2,source_GETs=0,bug='Qualification assumed OP005 audit has status key; actual immutable schema uses all_complete/all_entity_prefixes_exact/all_statuses_and_grid_coverage_exact',before_any_source_or_freeze=True,original_qualification_completed=False,bindings=bindings)
with (out/'preservation.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print('Second source-free incomplete qualification version preserved; no source GET')
