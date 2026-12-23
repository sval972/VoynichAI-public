from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E854_io as io,E854_contract as c,E854_reference as q
from tools.E854_verify import observations
from tools.E854_pairs import analyze
from tools.E854_pairs_reference import verify
io.verify();v=observations(io.REG,io.BASE+'/work',io.BASE+'/observations');reg=io.read(io.REG);old=io.read(reg['inherited_observation'])['observation'];assert c.observation(old,15) and q.observation(old,15)
rows=[old]+v['observations'];inventory=io.read('data/metadata/E854_pair_inventory.json');result=analyze(rows,inventory,v['status']=='COMPLETE_WINDOW');assert verify(rows,inventory,v['status']=='COMPLETE_WINDOW',result)
g=io.read('logs/storage_resume_2026_10_03/E854_pipeline_v1_guard.json');start=io.read(io.BASE+'/work/start.json');end=io.read(io.BASE+'/work/summary.json');assert g['worker_pid']==start['parent_pid'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc'] and g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
paths=list(io.read('data/metadata/E854_code_freeze.json')['bindings'])+list(reg['bindings'])+['data/metadata/E854_code_freeze.json',io.REG,'data/metadata/E854_pair_inventory.json']
paths += [p.relative_to(R).as_posix() for folder in [io.BASE+'/work',io.BASE+'/observations'] for p in io.local(folder).rglob('*') if p.is_file()]+[p.relative_to(R).as_posix() for p in (R/'data/metadata').glob('E854_page_*.json')]
paths += ['logs/storage_resume_2026_10_03/'+t+s for t in ['OP_E854_freeze_v1','E854_pipeline_v1'] for s in ['.log','_guard.json']]
a=dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE' if v['work']['ready'] else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='EXPLORATORY_SOURCE_CONTROL_CATALOGUE',P2=result['P2'],P3='NO_BOTANICAL_TRUTH_MODEL_OR_NATIVE_ADMISSION',**v,inherited_observation_metadata_only=reg['inherited_observation'],pair_inventory=result,bindings={p:io.sha(p) for p in sorted(set(paths))},original_final_once=True,external_expert_visual_or_botanical_verification=False,no_model_or_native=True);a['checked_bindings']=len(a['bindings']);io.write(io.BASE+'/independent_audit.json',a);print(json.dumps({k:a[k] for k in ['P0','P2','checked_bindings']}))
