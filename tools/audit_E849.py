from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E849_io as io
from tools.E849_verify import check
io.verify();reg=io.read('data/metadata/E849_preregistration.json');freeze=io.read('data/metadata/E849_code_freeze.json');bindings={**reg['bindings'],**freeze['bindings']}
for tag in ['E849_registration_v1','E849_qualification_v1','E849_freeze_v1','E849_pipeline_v1']:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
 for suffix in ['.log','_guard.json']:
  p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=io.sha(p)
start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json');g=io.read('logs/storage_resume_2026_10_03/E849_pipeline_v1_guard.json');assert freeze['utc']<start['utc'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc'] and g['worker_pid']==start['parent_pid']
value=check(io.BASE+'/run',io.SOURCE)
for p in io.local(io.BASE+'/run').rglob('*'):
 if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
io.write(io.BASE+'/independent_audit.json',dict(utc=io.now(),**value,checked_bindings=len(bindings),bindings=bindings,known_exposed_managed_source_not_original_HTTP_or_independent_witness=True,network_requests=0,image_views=0,external_review=False));print(json.dumps(dict(P0=value['P0'],P1=value['P1'],P2=value['P2'],checked_bindings=len(bindings))))
