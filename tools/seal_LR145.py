from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
a=read('results/LR145/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_LITERAL_ARUNDEL_RECORD' and a['checked_bindings']==184 and a['anchors']==12 and a['gates']==dict(P1='RECORD_IDENTITY_ONLY',P2='NOT_READY_OR_UNKNOWN',P3='OPERATIVE_RULES_NOT_READY')
for p,h in a['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
d=read('literature/notes/LR145/manual_record_observations.json');assert d['reported_startfolio_literal']=='100. b.' and d['reported_endfolio']=='UNKNOWN' and not d['record_specific_digitised_context'] and not d['original_manuscript_or_rules_read'] and d['other_record_folio_conflict']['resolution']=='UNKNOWN_NO_REPAIR'
for tag in ['OP_LR145_manual_observations_v1','OP_LR145_final_audit_v1']:
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
exposure=dict(managed_calls=1,searches=0,record_metadata_open=True,provided_line_labels=list(range(167)),source_role='Previously search-exposed primary catalogue DEVELOPMENT',gates=a['gates'],anchors=12,pointer_follows=0,ordinary_GETs=0,PDF_or_image_views=0,original_manuscript_or_rules_or_native_or_protected_body=False,reported_item_start='100. b.',reported_endfolio='UNKNOWN',record_specific_digitised_pointer=None,blank_field_not_global_availability_proof=True,unrelated_item25_folio_values=['224','124'],reported_Arundel_Oxford_dependency_not_verified=True,full_encoder='NOT_READY',all_owned_stages_ended=True,external_review=False)
with (R/'data/metadata/LR145_exposure_log.json').open('x',encoding='utf8') as f:json.dump(exposure,f,indent=2);f.write('\n')
b={}
for name in ['preregistration','code_freeze']:b.update(read('data/metadata/LR145_'+name+'.json')['bindings'])
paths=[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR145').glob('*') if p.is_file()]
for tag in ['OP_LR145_manual_observations_v1','OP_LR145_evidence_freeze_v1','OP_LR145_final_audit_v1']:
    for suffix in ['.log','_guard.json']:paths.append('logs/storage_resume_2026_10_03/'+tag+suffix)
note='LR145 CLOSED:one literal primaryrecordopen/167providedlines/12anchors; Arundel165item5/notarialart/start100.b/ownincipit =>P1RECORD_IDENTITY_ONLY. Blankdigitisedfield/genericadvice/unresolvedMDARK give P2NOT_READY_OR_UNKNOWN/no pointerfollow or globalabsenceclaim. ItemdateSecXIV vsrecord1300-1499/EnglishLatin separated, unrelateditem25 224/124 conflict preserved/endfolioUNKNOWN.34sourcefreechecks/eightactualprepare-finaldrivers/184bindingauditPASS/guardsclean/allstagesended. Zero original/PDF/image/native/protectedbody; Oxforddependencyreported/notfreshcollation, fullencoderNOT_READY. Next assess alreadyliteral MGH41pagePDF lead separately; oldfailures unchanged.'
print(seal('LR145','reports/LR145_LITERAL_ARUNDEL_RECORD_REPORT.md',note,paths,'Primary catalogue identity only; absent supplied public pointer and no historical rule/body admission',b))
