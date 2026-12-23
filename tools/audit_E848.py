from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E848_io as io
from tools.E848_verify import check
from tools.LR156_reference import analyze
io.verify();reg=io.read('data/metadata/E848_preregistration.json');freeze=io.read('data/metadata/E848_code_freeze.json');bindings={**reg['bindings'],**freeze['bindings']}
for tag in ['E848_registration_v1','E848_qualification_v1','E848_freeze_v1','E848_pipeline_v1']:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
 for suffix in ['.log','_guard.json']:
  p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=io.sha(p)
start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json');g=io.read('logs/storage_resume_2026_10_03/E848_pipeline_v1_guard.json');assert freeze['utc']<start['utc'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc'] and g['worker_pid']==start['parent_pid']
r=io.read('results/LR156/v1/run/receipt_00.json');original=analyze(r,io.local(io.SOURCE).read_bytes(),0);assert original==io.read('results/LR156/v1/run/analysis_00.json')['value'] and original['ready']is False
value=check(io.BASE+'/run',io.SOURCE)
for p in io.local(io.BASE+'/run').rglob('*'):
 if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
for p in ['results/LR156/v1/run/receipt_00.json','results/LR156/v1/run/analysis_00.json']:bindings[p]=io.sha(p)
io.write(io.BASE+'/independent_audit.json',dict(utc=io.now(),**value,checked_bindings=len(bindings),bindings=bindings,original_LR156_NOT_READY_reproduced_not_repaired=True,exploratory_changed_rule=True,external_review=False));print(json.dumps(dict(P0=value['P0'],P1=value['P1'],P2=value['P2'],checked_bindings=len(bindings))))
