from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1092_io as io
from tools.E1092_partial_preservation import validate
io.verify();io.guard('OP_E1092_final_v1');io.guard('OP_E1092_reading_prepare_v1')
g=io.read('logs/storage_resume_2026_10_03/OP_E1092_reading_return_v1_guard.json')
assert type(g['worker_returncode']) is int and g['worker_returncode']==1 and g['stop_reason'] is None and not g['storage_events']
for role in ['A','B']:
    t=io.read(io.BASE+'/run/'+role+'_terminal.json');assert t['child_ended'] is True and t['returncode']==0 and not t['timeout']
missing=[io.BASE+'/reading/return.json',io.BASE+'/semantic_assessment.json',io.BASE+'/semantic_mechanical_check.json','reports/E1092_FIXED_PAGE_THREE_COMPOSITION_DERIVATION_REPORT.md']
for tag in ['OP_E1092_closure_v1','OP_E1092_checkpoint306_v1']:
    missing+=['logs/storage_resume_2026_10_03/'+tag+x for x in ['.log','_guard.json']]
assert all(not io.local(x).exists() for x in missing)
pins=set(io.read(io.FREEZE)['bindings'])|{io.FREEZE,'tools/E1092_partial_preservation.py','tools/preserve_E1092_receipt_partial_OP.py','logs/storage_resume_2026_10_03/OP_E1092_reading_return_v1_guard.json','logs/storage_resume_2026_10_03/OP_E1092_reading_return_v1.log'}
pins.update(p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file())
p=dict(utc=io.now(),P0='PARTIAL_ORIGINAL_SOURCE_TEXT_RECEIPT_BYTE_MISMATCH',primary=None,is_original_P0_partial=True,additional_original_P0_partial=True,whole_display_observed_complete=True,whole_exact_byte_receipt=False,semantic_assessment_performed=False,normal_closure_performed=False,source_reader_workers_started=2,actual_window_displays=1,new_GETs=0,image_views=0,all_owned_children_ended=True,source_identity_preserved=True,no_original_rerun_or_backfill=True,no_source_text_or_pointer_mining=True,delivery_cause='UNVERIFIED: text-mode Windows output issued; owned-only diagnostic not yet performed. No original replay or normalization permitted.',original_missing_paths=missing,bindings={x:io.sha(x) for x in sorted(pins)})
checks=1;assert validate(p,[False]*len(missing),True)
for key in ['P0','primary','is_original_P0_partial','additional_original_P0_partial','whole_display_observed_complete','whole_exact_byte_receipt','semantic_assessment_performed','normal_closure_performed','source_reader_workers_started','actual_window_displays','new_GETs','image_views','all_owned_children_ended','source_identity_preserved','no_original_rerun_or_backfill','no_source_text_or_pointer_mining']:
    z=copy.deepcopy(p);z[key]='INVALID'
    try:validate(z,[False],True);accepted=True
    except Exception:accepted=False
    assert not accepted;checks+=1
for exists,hashes in [([],True),([True],True),([0],True),([False],False)]:
    try:validate(p,exists,hashes);accepted=True
    except Exception:accepted=False
    assert not accepted;checks+=1
p['owned_disposition_checks']=checks
io.write('data/metadata/E1092_process_partial.json',p)
io.write('data/metadata/E1092_process_outcome.json',{k:p[k] for k in ['utc','P0','primary','is_original_P0_partial','all_owned_children_ended']})
io.write('data/metadata/E1092_exposure_log.json',dict(utc=io.now(),source_SHA256=io.read(io.SPEC)['source_SHA256'],requested_embedded_text_physical_pages=[3],source_reader_workers_started=2,whole_window_displays=1,whole_display_observed_complete=True,whole_exact_byte_receipt=False,semantic_assessment_recorded=False,original_missing_paths=missing,source_role='DEVELOPMENT_QUARANTINED_ORIGINAL_RECEIPT_PARTIAL',new_GETs=0,source_image_views=0,no_original_rerun_or_backfill=True,no_source_text_or_pointer_mining=True,native_or_holdout_admission=False,all_owned_children_ended=True,no_pending_reading_intent=True))
print('E1092 original receipt partial preserved; whole display complete but exact receipt failed; no semantic assessment/replay/normal backfill.')
