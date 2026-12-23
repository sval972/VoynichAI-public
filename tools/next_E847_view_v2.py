from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E847_io as io
from tools.E847_verify_v2 import work
from tools.E846_view_contract import choose
io.verify();g=io.read('logs/storage_resume_2026_10_03/E847_pipeline_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];v=work('data/metadata/E847_preregistration.json',io.BASE+'/work');assert v['ready']
folder=io.BASE+'/observations';io.local(folder).mkdir(exist_ok=True);obs={io.read(p.relative_to(R).as_posix())['PDF_page']:io.read(p.relative_to(R).as_posix()) for p in io.local(folder).glob('*_observation.json')};intents={io.read(p.relative_to(R).as_posix())['PDF_page'] for p in io.local(folder).glob('*_view_intent.json')};row=choose(v['pages'],obs,intents,io.local(folder+'/stop.json').exists())
if row is not None:
 stem=folder+f"/{row['PDF_page']:02}";io.write(stem+'_view_intent.json',dict(utc=io.now(),**row,original_view_intent_only=True));print(json.dumps(dict(PDF_page=row['PDF_page'],path=str(io.local(row['path'])),sha256=row['sha256'],pixels=row['pixels'])))
else:print('BOTH_VIEWS_COMPLETE')
