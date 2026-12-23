from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E799_io import *
verify();g=read('logs/storage_resume_2026_10_03/E799_pre_view_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
a=read('results/E799/v1/pre_view_audit.json');assert a['status']=='PASS_SCOPED_PRE_VIEW'
for p,h in a['bindings'].items():assert sha(p)==h,p
folder=local('results/E799/v1/observations');folder.mkdir(exist_ok=True)
for row in a['pages']:
    i=row['PDF_page'];prefix=f'results/E799/v1/observations/{i:02}'
    if local(prefix+'_observation.json').exists():continue
    assert not local(prefix+'_view_intent.json').exists(),'existing intent: recover explicitly; never automatic re-view'
    write(prefix+'_view_intent.json',dict(utc=now(),PDF_page=i,path=row['path'],sha256=row['sha256'],full_page_original=True,view_intent_not_execution_proof=True))
    print(str(local(row['path'])));break
else:print('ALL_EIGHT_OBSERVATIONS_COMPLETE')
