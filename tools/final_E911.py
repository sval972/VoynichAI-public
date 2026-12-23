from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E911_io as io,E911_contract as A,E911_reference as B
from tools.E911_gate import check
from tools.E911_verify import observations,work
io.permit();io.guard('OP_E911_pipeline_v1')
paths=set(io.read(io.FREEZE)['bindings'])|set(io.read(io.REG)['bindings'])|{io.FREEZE,io.REG}
for folder in [io.BASE+'/work',io.BASE+'/observations']:
 if io.local(folder).exists():paths.update(p.relative_to(R).as_posix()for p in io.local(folder).rglob('*')if p.is_file())
paths.update(p.relative_to(R).as_posix()for p in(R/'data/metadata').glob('E911_page_*.json'))
for tag in ['OP_E911_freeze_v1','OP_E911_launch_gate_v1','OP_E911_pipeline_v1','OP_E911_pre_view_final_v1']:
 for suf in ['.log','_guard.json']:
  p='logs/storage_resume_2026_10_03/'+tag+suf
  if io.local(p).exists():paths.add(p)
snapshot=io.BASE+'/independent_pre_view_audit.json'
if io.local(snapshot).exists():paths.add(snapshot)
common=dict(utc=io.now(),bindings={p:io.sha(p)for p in sorted(paths)},
 no_model_threshold_native_or_XMLalignment_admission=True,external_expert_visual_verification=False,
 original_final_once=True,E909_date_measurement_limit_and_E908_count_failure_unchanged=True)
if not io.local(snapshot).exists():
 w=work(io.REG,io.BASE+'/work')
 a=dict(**common,P0='PARTIAL_REQUIRED_PRE_VIEW_STAGE',P1='UNASSESSED',P2='NOT_VIEWED',P3='DISCOVERY_NO_MODEL_NATIVE',
  prediction_pass=None,inventory=None,observations=[],all_owned_children_ended=w['all_owned_children_ended'],
  missing_original_receipts=[snapshot],no_backfill_or_source_rerun=True)
else:
 check(snapshot);v=observations(io.REG,io.BASE+'/work',io.BASE+'/observations')
 for row in v['observations']:assert A.observation(row,row['PDF_page'])and B.observation(row,row['PDF_page'])
 inv=A.inventory(v['observations']);assert inv==B.inventory(v['observations'])
 a=dict(**common,P0='PASS_SCOPED_PROVENANCE'if v['work']['ready']else'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',
  P1=('TARGET_PLATE_ONE_PAIR_CANDIDATE_ONLY'if inv['selected_target_pair']is not None else'NO_TARGET_PLATE_ONE_PAIR_IN_FIXED_WINDOW')if inv['all_fixed_pages_complete']else'PARTIAL_DISCOVERY_WINDOW',
  P2=v['status'],P3='DISCOVERY_NO_MODEL_NATIVE',**v,inventory=inv,prediction_pass=inv['primary_prediction_pass'],
  all_owned_children_ended=v['work']['all_owned_children_ended'])
io.write(io.BASE+'/independent_audit.json',a)
print('E911 original post-view final retained; no source values displayed.')
