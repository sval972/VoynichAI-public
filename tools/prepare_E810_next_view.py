from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E810_io as io
io.verify();a=io.read(io.BASE+'/pre_view_audit.json');g=io.read('logs/storage_resume_2026_10_03/OP_E810_pre_view_v1_guard.json');s=io.read(io.BASE+'/pre_view_supervisor.json')
assert a['ready'] and g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and s['child_ended'] and s['returncode']==0 and not s['timeout'] and s['utc']<=g['finished_utc']
for p,h in a['bindings'].items():assert io.sha(p)==h
io.local(io.BASE+'/observations').mkdir(exist_ok=True);assert not io.local(io.BASE+'/observations/stop.json').exists()
for r in a['images']:
    stem=io.BASE+'/observations/%02d'%r['PDF_page']
    if io.local(stem+'_observation.json').exists():assert io.read(stem+'_observation.json')['view_status']=='COMPLETE';continue
    assert not io.local(stem+'_view_intent.json').exists(),'pending intent, no retry'
    io.write(stem+'_view_intent.json',dict(**r,utc=io.now(),repeat_known_development=True));print(json.dumps(dict(PDF_page=r['PDF_page'],path=str(io.local(r['path'])),sha256=r['sha256'],pixels=r['pixels'])));break
else:print('ALL_FIVE_COMPLETE')
