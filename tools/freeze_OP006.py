from pathlib import Path
from datetime import datetime,timezone
import json,ast,hashlib
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
q=read('results/OP006/v1/qualification.json');assert q['status']=='PASS' and q['no_network_or_raw_body_reads'] and q['actual_builder_lookup_audit_driver'] and q['positive_and_unmatched_branches']
g=read('logs/storage_resume_2026_10_03/OP006_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'];assert not (R/'data/metadata/OP006_source_history_index.json').exists()
paths=[p.relative_to(R).as_posix() for p in R.glob('tools/*OP006*.py')]+['tools/lookup_source_history.py','data/metadata/OP006_preregistration.json','logs/storage_resume_2026_10_03/OP006_qualification_v1.log','logs/storage_resume_2026_10_03/OP006_qualification_v1_guard.json']+[p.relative_to(R).as_posix() for p in (R/'results/OP006/v1').rglob('*') if p.is_file()]
for p in paths:
    if p.endswith('.py'):ast.parse((R/p).read_text(encoding='utf8'),filename=p)
x=dict(utc=datetime.now(timezone.utc).isoformat(),before_real_index=True,registration_commit='6b61a8783',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths},no_network_or_raw_body_or_corpus_reads=True)
with (R/'data/metadata/OP006_code_freeze.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(dict(before_index=True,bindings=len(paths))))
