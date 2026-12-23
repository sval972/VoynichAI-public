from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import OP014_io as io
from tools.OP014_preparation_preservation import check,validate
assert check();io.guard('OP_OP014_closure_v1');c=io.read('logs/resume_20261019_checkpoint_312.json');assert c['closed_scopes']==396 and c['total_original_P0_partial_scopes']==31;p=io.read('data/metadata/OP014_preparation_outcome.json');checks=1
for key,val in [('readiness',1),('actual_study_registered',True),('actual_collection_authorized',True),('human_reviewers',False),('human_reviewers',1),('real_responses',1),('source_views',1),('E813_regraded',True),('all_owned_children_ended',1)]:
    z=copy.deepcopy(p);z[key]=val
    try:validate(z);ok=True
    except Exception:ok=False
    assert not ok;checks+=1
report='reports/OP014_LOCAL_REVIEW_STUDY_DRAFT_PREPARATION_REPORT.md';extra='reports/OP014_SCOPE_CLARIFICATION.md';io.write('data/metadata/OP014_scope_clarification_seal.json',dict(utc=io.now(),original_report=report,original_report_SHA256=io.sha(report),original_manifest_SHA256=io.sha('results/OP014/report_artifact_manifest.json'),additive_scope_clarification=extra,additive_SHA256=io.sha(extra),no_fresh_image_comparison_or_result_regrade=True))
paths=['logs/resume_20261019_checkpoint_312.json','data/metadata/OP014_preparation_outcome.json','data/metadata/OP014_exposure_log.json','results/OP014/report_artifact_manifest.json',report,extra,'data/metadata/OP014_scope_clarification_seal.json','tools/OP014_preparation_preservation.py','tools/extend_checkpoint312_OP014_OP.py','logs/storage_resume_2026_10_03/OP_OP014_closure_v1_guard.json']
io.write('logs/resume_20261023_checkpoint312_OP014_preparation_extension.json',dict(utc=io.now(),status='COMPLETE_OPERATIONAL_LOCAL_STUDY_PREP_NOT_A_NEW_SCIENTIFIC_CHECKPOINT',checkpoint=312,closed_scopes=396,original_P0_partials=31,technical_nonpasses=6,OP014_human_reviewers=0,OP014_real_responses=0,OP014_source_views=0,OP014_actual_collection_authorized=False,OP014_actual_study_registered=False,owned_preparation_disposition_checks=checks,goal_active_target_remaining_percent=1,bindings={p:io.sha(p) for p in paths}));print('CP312 OP014 operational extension ready;396closed/31partials/sixnonpasses unchanged; no real collection/image access.')
