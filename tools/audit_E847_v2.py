from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E847_io as io
from tools.E847_verify_v2 import work
from tools.E847_reference_v2 import observation,agrees
from tools.E847_geometry_worker import geometry
from tools.E847_png_worker import png
from tools.E847_inventory_reference import verify
io.verify();reg=io.read('data/metadata/E847_preregistration.json');f=io.read('data/metadata/E847_code_freeze.json');bindings={**reg['bindings'],**f['bindings']};v=work('data/metadata/E847_preregistration.json',io.BASE+'/work');obs=[]
for tag in ['E847_registration_v1','E847_qualification_v2','E847_freeze_v1','E847_pipeline_v1','OP_E847_inventory_v1']:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
 for suffix in ['.log','_guard.json']:
  p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=io.sha(p)
s=io.read(io.BASE+'/work/start.json');e=io.read(io.BASE+'/work/summary.json');g=io.read('logs/storage_resume_2026_10_03/E847_pipeline_v1_guard.json');assert f['utc']<s['utc'] and g['started_utc']<=s['utc']<=e['utc']<=g['finished_utc'] and g['worker_pid']==s['parent_pid']
if v['ready']:
 assert agrees(geometry(io.local(reg['source_path']),reg['fixed_PDF_pages'],144),io.read(io.BASE+'/work/geometry_audit.json')['reference']);last=e['utc']
 for row in v['pages']:
  assert png(row['path'],row['pixels'])=={k:row[k] for k in ['path','sha256','bytes','pixels','mode','bits','full_frame']}
  stem=io.BASE+f"/observations/{row['PDF_page']:02}"
  if not io.local(stem+'_view_intent.json').exists():break
  i=io.read(stem+'_view_intent.json');o=io.read(stem+'_observation.json');raw=io.read(o['input_path']);assert observation(o,row) and o['input_sha256']==io.sha(o['input_path']) and all(o[k]==x for k,x in raw.items()) and last<=i['utc']<=o['utc'];last=o['utc'];obs.append(o)
  for tag in [f"OP_E847_next{row['PDF_page']:02}_v1",f"OP_E847_record{row['PDF_page']:02}_v1"]:
   gg=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert gg['worker_returncode']==0 and not gg['stop_reason'] and not gg['storage_events']
   for suffix in ['.log','_guard.json']:
    p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=io.sha(p)
  if o['view_status']!='COMPLETE':assert io.local(io.BASE+'/observations/stop.json').exists();break
assert len(list(io.local(io.BASE+'/observations').glob('*_view_intent.json')))==len(obs)==len(list(io.local(io.BASE+'/observations').glob('*_observation.json')))
value=io.read('data/metadata/E847_inventory_input.json');out=io.read(io.BASE+'/inventory.json');assert verify(obs,value,reg['fixed_PDF_pages'],out['value']) and out['input_sha256']==io.sha('data/metadata/E847_inventory_input.json')
for folder in ['work','observations']:
 for p in io.local(io.BASE+'/'+folder).rglob('*'):
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
for p in [io.BASE+'/inventory.json','data/metadata/E847_inventory_input.json']+[o['input_path'] for o in obs]:bindings[p]=io.sha(p)
result=dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE' if v['ready'] else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',**out['value'],source_sha256=reg['source_sha256'],pages_viewed=[o['PDF_page'] for o in obs],checked_bindings=len(bindings),bindings=bindings,all_actual_children_ended=True,external_review=False)
io.write(io.BASE+'/independent_audit.json',result);print(json.dumps({k:result[k] for k in ['P0','P1','P2','checked_bindings']}))
