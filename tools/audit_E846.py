from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E846_io as io
from tools.E846_verify import work,decision
from tools.E846_reference import observation
from tools.E846_png_worker import png
from tools.E846_geometry_worker import geometry
io.verify();reg=io.read('data/metadata/E846_preregistration.json');freeze=io.read('data/metadata/E846_code_freeze.json');bindings={**reg['bindings'],**freeze['bindings']};v=work('data/metadata/E846_preregistration.json',io.BASE+'/work');obs=[]
for tag in ['E846_registration_v1','E846_qualification_v1','E846_freeze_v1','E846_pipeline_v1','OP_E846_decision_v1']:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
 for suffix in ['.log','_guard.json']:
  p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=io.sha(p)
start=io.read(io.BASE+'/work/start.json');end=io.read(io.BASE+'/work/summary.json');g=io.read('logs/storage_resume_2026_10_03/E846_pipeline_v1_guard.json');assert freeze['utc']<start['utc'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc'] and g['worker_pid']==start['parent_pid']
if v['ready']:
 assert geometry(io.local(reg['source_path']),[31,32],144)==io.read(io.BASE+'/work/geometry_audit.json')['producer']
 for row in v['pages']:assert png(row['path'],row['pixels'])=={k:row[k] for k in ['path','sha256','bytes','pixels','mode','bits','full_frame']}
 last=end['utc']
 for row in v['pages']:
  stem=io.BASE+f"/observations/{row['PDF_page']:02}"
  if not io.local(stem+'_view_intent.json').exists():break
  i=io.read(stem+'_view_intent.json');o=io.read(stem+'_observation.json');assert observation(o,row,reg['record_keys']) and last<=i['utc']<=o['utc'];last=o['utc'];assert o['input_sha256']==io.sha(o['input_path']);original=io.read(o['input_path']);assert original['PDF_page']==row['PDF_page'] and all(o[k]==value for k,value in original.items());obs.append(o)
  if o['view_status']!='COMPLETE':assert io.local(io.BASE+'/observations/stop.json').exists();break
assert len(list(io.local(io.BASE+'/observations').glob('*_view_intent.json')))==len(obs)==len(list(io.local(io.BASE+'/observations').glob('*_observation.json')))
for o in obs:
 for tag in ['OP_E846_next'+str(o['PDF_page'])+'_v1','OP_E846_record'+str(o['PDF_page'])+'_v1']:
  g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
  for suffix in ['.log','_guard.json']:
   p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=io.sha(p)
records=io.read('data/metadata/E846_decision_input.json');d=io.read(io.BASE+'/decision.json');expected=decision(obs,records,reg);assert d['value']==expected and d['input_sha256']==io.sha('data/metadata/E846_decision_input.json')
for folder in ['work','observations']:
 for p in io.local(io.BASE+'/'+folder).rglob('*'):
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
for p in [io.BASE+'/decision.json','data/metadata/E846_decision_input.json']+[o['input_path'] for o in obs]:bindings[p]=io.sha(p)
out=dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE' if v['ready'] else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',**expected,source_sha256=reg['source_sha256'],pages_viewed=[o['PDF_page'] for o in obs],checked_bindings=len(bindings),bindings=bindings,prior_identity_reused_not_independent=True,semantic_observers=1,all_actual_children_ended=True,external_review=False)
io.write(io.BASE+'/independent_audit.json',out);print(json.dumps({k:out[k] for k in ['P0','P1','P2','checked_bindings']}))
