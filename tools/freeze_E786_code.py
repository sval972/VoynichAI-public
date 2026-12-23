from pathlib import Path
import sys,json,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E786_io import read,write,sha,now
q=read('results/E786/v1/qualification.json');assert q['status']=='PASS' and q['source_free'] and q['no_historical_selected_geometry_or_pixels'] and len(q['geometry_cases'])==13
g=read('logs/storage_resume_2026_10_03/E786_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert not (R/'results/E786/v1/pre_render_geometry.json').exists() and not (R/'results/E786/v1/pages').exists()
typed=read('results/E786/v1/window_fixture_records_v2.json');assert typed['status']=='PASS' and typed['source_free'] and typed['original_sha256']==sha('results/E786/v1/qualification.json')
g=read('logs/storage_resume_2026_10_03/E786_window_records_v2_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for p,h in read('data/metadata/E786_preregistration.json')['bindings'].items():assert sha(p)==h,p
paths=q['AST_paths']+['tools/qualify_E786_window_records_v2.py','results/E786/v1/window_fixture_records_v2.json','data/metadata/E786_preregistration.json','results/E786/v1/qualification.json','results/E786/v1/runtime_qualification.json','results/E786/v1/runtime.stdout.bin','results/E786/v1/runtime.stderr.bin','results/E786/v1/exclusive_fixture.json']
for p in q['AST_paths']:ast.parse((R/p).read_text(),filename=p)
write('data/metadata/E786_code_freeze.json',dict(utc=now(),before_selected_geometry_pixels_views=True,registration_commit='7558e222d',renderer=q['renderer'],bindings={p:sha(p) for p in paths}))
print('E786 producer and separate checks frozen before selected source geometry/pixels/views')
