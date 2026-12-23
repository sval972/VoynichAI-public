"""Preserve v3 synthetic-date failure; additive qualifier/guard version only."""
from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1];folder=R/'results/E839/source_free_failure_v3';folder.mkdir(exist_ok=False)
paths=list((R/'tools').glob('*E839*_v3.py'))+[R/'logs/storage_resume_2026_10_03/E839_qualification_v3.log',R/'logs/storage_resume_2026_10_03/E839_qualification_v3_guard.json']
with (folder/'preservation.json').open('x',encoding='utf8') as f:json.dump(dict(reason='Earlier page-count substitution also changed negative synthetic timestamp 2025-12-31 into invalid 2025-8-31; staged pipeline cases passed, qualifier stopped in preflight fixture before source access',actual_source_parse_render_views=0,actual_P0_failure=False,bindings={p.relative_to(R).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),f,indent=2);f.write('\n')
for stem in ['qualify_E839','qualify_E839_driver','E839_preflight','freeze_E839','audit_E839','run_E839_geometry_audit','run_E839_pre_view','run_E839_final']:
 s=(R/'tools'/str(stem+'_v3.py')).read_text()
 s=s.replace('tools/qualify_E839_driver_v3.py','tools/qualify_E839_driver_v4.py').replace('tools/qualify_E839_v3.py','tools/qualify_E839_v4.py').replace('tools.E839_preflight_v3 import','tools.E839_preflight_v4 import').replace('tools/audit_E839_v3.py','tools/audit_E839_v4.py').replace('tools.audit_E839_v3 as audit','tools.audit_E839_v4 as audit').replace('E839_qualification_v3','E839_qualification_v4')
 if stem in ['qualify_E839','qualify_E839_driver']:s=s.replace('qualification_v3','qualification_v4').replace('2025-8-31T23:59:59','2025-12-31T23:59:59')
 with (R/'tools'/str(stem+'_v4.py')).open('x',encoding='utf8') as f:f.write(s)
print('E839v3 failure retained; v4 qualifier restores valid negative timestamp, no source access.')
