from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,ast
R=Path(__file__).resolve().parents[1];sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
failure=json.loads((R/'logs/storage_resume_2026_10_03/E778_full_view_v1_guard.json').read_text())
assert failure['worker_returncode']==2 and not failure['storage_events'] and not failure['stop_reason']
assert not (R/'results/E778/v1/views').exists()
old=(R/'tools/audit_E778_final.py').read_text()
new=old.replace("'full_view']","'full_view_v2']").replace("f'logs/storage_resume_2026_10_03/E778_{tag}_v1_guard.json'","f'logs/storage_resume_2026_10_03/E778_{tag}_v1_guard.json'")
# Keep all original gates; the corrected operational tag is full_view_v2_v1.
new=new.replace("P0='PASS_SCOPED_PROVENANCE'","P0='PARTIAL_DELAYED_FULL_VIEW_CHECKPOINT_AND_POST_EXPOSURE_OPERATIONAL_AUDIT_ADDENDUM'")
anchor="assert not (R/'results/E778/v1/measurements').exists()"
new=new.replace(anchor,anchor+"\naddendum=read('data/metadata/E778_operational_audit_addendum.json')\nfor p,h in addendum['bindings'].items():assert sha(p)==h,p\nassert addendum['source_image_views_before_addendum']==2 and addendum['old_full_view_guard_returncode']==2\nassert read('logs/storage_resume_2026_10_03/E778_full_view_v1_guard.json')['worker_returncode']==2\n")
dest=R/'tools/audit_E778_final_operational_v2.py'
with dest.open('x',encoding='utf-8') as f:f.write(new)
for p in ['tools/checkpoint_E778_full.py','tools/checkpoint_E778_59.py','tools/audit_E778_final_operational_v2.py']:ast.parse((R/p).read_text())
paths=['tools/audit_E778_final.py','tools/audit_E778_final_operational_v2.py','tools/checkpoint_E778_full.py','tools/checkpoint_E778_59.py','logs/storage_resume_2026_10_03/E778_full_view_v1_guard.json','logs/storage_resume_2026_10_03/E778_full_view_v1.log','tools/prepare_E778_operational_addendum.py']
v=dict(utc=datetime.now(timezone.utc).isoformat(),source_image_views_before_addendum=2,views=['full rendered page','row59crop'],before_remaining_six_crop_views=True,old_full_view_guard_returncode=2,reason='Storage guard accepts script path only; passing quoted script plus arguments made Python try a nonexistent filename. No recorder launched. Full note persistence delayed past first crop view.',old_checker_and_freezes_unchanged=True,P0='PARTIAL_OPERATIONAL_RECORD_ORDER',no_scientific_gate_relaxed=True,bindings={p:sha(p) for p in paths})
with (R/'data/metadata/E778_operational_audit_addendum.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print('Operational addendum frozen after two views; original failure/checker preserved, P0 partial')
