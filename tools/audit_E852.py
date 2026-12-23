from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E852_io as io
from tools.E852_verify import observations
from tools import E852_contract as p,E852_reference as q
io.verify();v=observations(io.REG,io.BASE+'/work',io.BASE+'/observations');g=io.read('logs/storage_resume_2026_10_03/E852_pipeline_v1_guard.json');start=io.read(io.BASE+'/work/start.json');end=io.read(io.BASE+'/work/summary.json');assert g['worker_pid']==start['parent_pid'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc'] and g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
paths=list(io.read('data/metadata/E852_code_freeze.json')['bindings'])+list(io.read(io.REG)['bindings'])+['data/metadata/E852_code_freeze.json',io.REG]
paths += [p.relative_to(R).as_posix() for folder in [io.BASE+'/work',io.BASE+'/observations'] for p in io.local(folder).rglob('*') if p.is_file()]
paths += [p.relative_to(R).as_posix() for p in (R/'data/metadata').glob('E852_page_*.json')]+['logs/storage_resume_2026_10_03/'+t+s for t in ['OP_E852_freeze_v1','E852_pipeline_v1'] for s in ['.log','_guard.json']]
inventory=p.inventory(v['observations']);assert inventory==q.inventory(v['observations'])
a=dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE' if v['work']['ready'] else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='FIXED_WINDOW_BIBLIOGRAPHY_EVIDENCE_ONLY',P2=v['status'],P3='NO_BOTANICAL_CONTROL_MODEL_OR_NATIVE_ADMISSION',**v,inventory=inventory,bindings={p:io.sha(p) for p in sorted(set(paths))},original_final_once=True,external_expert_visual_verification=False,no_OCR_text_extraction_model_or_native=True);a['checked_bindings']=len(a['bindings']);io.write(io.BASE+'/independent_audit.json',a);print(json.dumps({k:a[k] for k in ['P0','P2','checked_bindings']}))
