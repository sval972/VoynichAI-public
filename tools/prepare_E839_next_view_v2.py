from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E839_io_v2 as io
io.verify();a=io.read(io.BASE+'/pre_view_audit.json');assert a['ready'];g=io.read('logs/storage_resume_2026_10_03/OP_E839_pre_view_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];x=io.read(io.BASE+'/pre_view_supervisor.json');assert x['child_ended'] and x['returncode']==0 and not x['timeout'] and x['utc']<=g['finished_utc']
for p,h in a['bindings'].items():assert io.sha(p)==h,p
io.local(io.BASE+'/observations').mkdir(exist_ok=True)
assert not io.local(io.BASE+'/observations/stop.json').exists(),'closed after incomplete view'
for prior in io.local(io.BASE+'/observations').glob('*_observation.json'):assert io.read(prior.relative_to(io.R).as_posix())['view_status']=='COMPLETE','incomplete view must checkpoint, no next view'
for row in a['pages']:
    prefix=io.BASE+f"/observations/{row['PDF_page']:02}"
    if io.local(prefix+'_observation.json').exists():continue
    assert not io.local(prefix+'_view_intent.json').exists(),'pending intent: no automatic repeat view'
    io.write(prefix+'_view_intent.json',dict(utc=io.now(),**row,view_intent_not_display_proof=True));print(json.dumps(dict(next_PDF_page=row['PDF_page'],path=str(io.local(row['path'])),sha256=row['sha256'],pixels=row['pixels'])));break
else:print('ALL_EIGHT_OBSERVATIONS_COMPLETE')
