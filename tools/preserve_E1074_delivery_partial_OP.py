from pathlib import Path
import sys,json,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1074_io as io
from tools.E1074_partial_preservation import validate
io.verify();io.guard('OP_E1074_final_v1');io.guard('OP_E1074_reading_prepare_v1')
root=io.BASE+'/reading';intent=io.read(root+'/intent.json')
assert io.local(intent['path']).stat().st_size==intent['bytes']and io.sha(intent['path'])==intent['SHA256']
assert intent['source_views']==1
# Do not parse the private aggregate, source text or retained original return again.
for role in ['A','B']:
    t=io.read(io.BASE+'/run/'+role+'_terminal.json');assert t['returncode']==0 and t['child_ended']and not t['timeout']
missing=[root+'/return.json',io.BASE+'/semantic_assessment.json',io.BASE+'/semantic_mechanical_check.json','reports/E1074_HOMUS_PAPER_RECORDING_CONTRACT_REPORT.md']
for phase in ['reading_return','closure']:
    missing+=['logs/storage_resume_2026_10_03/OP_E1074_'+phase+'_v1'+suffix for suffix in ['.log','_guard.json']]
assert all(not io.local(p).exists()for p in missing)
io.write(root+'/truncated_delivery.json',dict(utc=io.now(),status='ENCLOSING_DISPLAY_TRUNCATED',exact_original_tool_return_retained=True,retained_return_SHA256=io.sha(root+'/original_tool_return.json'),retained_output_matches_intent_checked_before_display=True,original_exact_return_check_tool_exit_code=0,aggregate_bytes=intent['bytes'],original_once=True,observed_delivery_marker='903 tokens truncated',exact_visible_and_omitted_extents='UNKNOWN',complete_human_delivery_NOT_VERIFIED=True,original_intent_consumed_no_replay=True,inner_and_outer_requested_token_budget=40000,underlying_enclosing_limit_or_cause='NOT_VERIFIED'))
pins=set(io.read(io.FREEZE)['bindings'])|{io.FREEZE,'tools/E1074_partial_preservation.py','tools/preserve_E1074_delivery_partial_OP.py','experiments/E1074_ORIGINAL_DELIVERY_STOP_ADDENDUM.md'}
pins.update(p.relative_to(R).as_posix()for p in io.local(io.BASE).rglob('*')if p.is_file())
acq=io.read(io.BASE+'/acquisition.json');assert acq['logical_open_calls']==1 and acq['entity']is not None;pins.add(acq['entity']['path'])
p=dict(utc=io.now(),P0='PARTIAL_ORIGINAL_SOURCE_TEXT_DELIVERY_TRUNCATED',P1='COMPLETE_OBSERVER_RECEIPT_NOT_VERIFIED',primary=None,is_original_P0_partial=True,additional_original_P0_partial=True,logical_GET_calls=1,text_actors_started=2,all_owned_children_ended=True,exact_original_tool_return_retained=True,original_intent_consumed_TRUNCATED=True,no_replay_or_result_mining=True,normal_reading_and_semantic_and_closure_not_backfilled=True,complete_human_delivery_NOT_VERIFIED=True,exact_visible_and_omitted_extents='UNKNOWN',original_missing_paths=missing,bindings={x:io.sha(x)for x in sorted(pins)})
assert validate(p,[False]*len(missing),True);cases=1
for key in ['P0','P1','primary','is_original_P0_partial','additional_original_P0_partial','logical_GET_calls','text_actors_started','all_owned_children_ended','exact_original_tool_return_retained','original_intent_consumed_TRUNCATED','no_replay_or_result_mining','normal_reading_and_semantic_and_closure_not_backfilled','complete_human_delivery_NOT_VERIFIED','exact_visible_and_omitted_extents']:
    bad=copy.deepcopy(p);bad[key]='INVALID'
    try:validate(bad,[False],True);rejected=False
    except AssertionError:rejected=True
    assert rejected;cases+=1
for absent,hashes in [([],True),([True],True),([False],False)]:
    try:validate(p,absent,hashes);rejected=False
    except AssertionError:rejected=True
    assert rejected;cases+=1
p['owned_disposition_cases']=cases;io.write('data/metadata/E1074_process_partial.json',p)
io.write('data/metadata/E1074_process_outcome.json',{k:p[k]for k in ['utc','P0','P1','primary','is_original_P0_partial','all_owned_children_ended']})
io.write('data/metadata/E1074_exposure_log.json',dict(utc=io.now(),logical_GET_calls=1,source_PDF_text_actors=2,source_window_attempts=1,source_window_delivery='TRUNCATED',complete_human_delivery_NOT_VERIFIED=True,exact_visible_and_omitted_extents='UNKNOWN',all_source_contents_DEVELOPMENT_quarantined=True,source_images_or_unselected_page_text_API_requested=False,semantic_judgment_recorded=False,no_finding_or_pointer_recovery=True,no_native_dataset_or_holdout_admission=True,all_owned_children_ended=True,no_pending_reading_intents=True,original_missing_paths=missing))
print('E1074 original source delivery PARTIAL preserved; no source text, finding or pointer replayed; normal paths remain absent.')
