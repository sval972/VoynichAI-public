"""Preserve v2's premature binding of its own stdout log; never rewrite v2."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
a=read('results/E799/v1/independent_audit_v2.json');changed={p:dict(original=h,current=sha(p)) for p,h in a['bindings'].items() if sha(p)!=h}
p='logs/storage_resume_2026_10_03/E799_failure_preservation_v2.log'
assert set(changed)=={p} and changed[p]['original']==hashlib.sha256(b'').hexdigest()
line=json.loads((R/p).read_text());assert line=={k:a[k] for k in ['status','P0','P1','P2','checked_bindings']}
g=read('logs/storage_resume_2026_10_03/E799_failure_preservation_v2_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
failed=read('logs/storage_resume_2026_10_03/OP_E799_seal_v1_guard.json');assert failed['worker_returncode']==1 and not failed['storage_events'] and not failed['stop_reason']
log=(R/'logs/storage_resume_2026_10_03/OP_E799_seal_v1.log').read_text();assert log.strip().endswith('AssertionError: '+p)
assert not (R/'results/E799/report_artifact_manifest.json').exists() and not (R/'data/metadata/E799_exposure_log.json').exists()
bindings={p:sha(p) for p in a['bindings']}
for p in ['results/E799/v1/independent_audit_v2.json','tools/seal_E799.py','tools/verify_E799_post_close_v3.py','logs/storage_resume_2026_10_03/E799_failure_preservation_v2_guard.json','logs/storage_resume_2026_10_03/OP_E799_seal_v1.log','logs/storage_resume_2026_10_03/OP_E799_seal_v1_guard.json']:bindings[p]=sha(p)
out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_ADDITIVE_POST_CLOSE_PRESERVATION',P0=a['P0'],original_v2_fresh_all_bindings_pass=False,original_v2_sha256=sha('results/E799/v1/independent_audit_v2.json'),changed_original_binding=changed,final_hashes=bindings,source_or_criteria_unchanged=True,no_request_or_parser_or_view_repeat=True,failed_seal_preserved_no_indices_mutated=True)
with (R/'results/E799/v1/post_close_preservation_addendum_v3.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print(json.dumps(dict(status=out['status'],fresh_hashes=len(bindings),changed_original_paths=1,P0=out['P0'])))
