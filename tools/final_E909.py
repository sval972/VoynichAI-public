from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E909_io as io
from tools.E909_verify import observations
from tools import E909_contract as p,E909_reference as q
io.permit();g=io.guard('OP_E909_pipeline_v1')
v=observations(io.REG,io.BASE+'/work',io.BASE+'/observations')
start=io.read(io.BASE+'/work/start.json');end=io.read(io.BASE+'/work/summary.json')
assert g['worker_pid']==start['parent_pid']and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc']
inventory=p.inventory(v['observations']);assert inventory==q.inventory(v['observations'])
paths=set(io.read(io.FREEZE)['bindings'])|set(io.read(io.REG)['bindings'])|{io.FREEZE,io.REG}
for folder in [io.BASE+'/work',io.BASE+'/observations']:
 paths.update(p.relative_to(R).as_posix()for p in io.local(folder).rglob('*')if p.is_file())
paths.update(p.relative_to(R).as_posix()for p in(R/'data/metadata').glob('E909_page_*.json'))
paths.update('logs/storage_resume_2026_10_03/'+t+s for t in ['OP_E909_freeze_v1','OP_E909_launch_gate_v1','OP_E909_pipeline_v1']for s in ['.log','_guard.json'])
complete=v['status']=='COMPLETE_WINDOW';refs=inventory['HIGH_printed_bibliographic_literals']
pred=dict(HIGH_printed_title_in_fixed_complete_window=any(r['role']=='TITLE'for r in refs)if complete else None,
 HIGH_printed_publicationdate_in_fixed_complete_window=any(r['role']=='DATE'for r in refs)if complete else None)
a=dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE'if v['work']['ready']else'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',
 P1='FIXED_WINDOW_BIBLIOGRAPHY_EVIDENCE_ONLY',P2=v['status'],P3='NO_BOTANICAL_CONTROL_MODEL_OR_NATIVE_ADMISSION',
 **v,inventory=inventory,predictions=pred,prediction_pass=all(pred.values())if complete else None,
 bindings={p:io.sha(p)for p in sorted(paths)},original_final_once=True,
 all_owned_children_ended=v['work']['all_owned_children_ended'],external_expert_visual_verification=False,
 PDF_only_question_failed_XML_count_alignment_unchanged=True,no_OCR_text_extraction_model_or_native=True)
io.write(io.BASE+'/independent_audit.json',a)
print('E909 original independent post-view final retained; no source values displayed.')
