from pathlib import Path
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
from tools.E803_reference import payload
read=lambda p:json.loads((R/p).read_text(encoding='utf8'));sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
a=read('results/E803/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_WILLIS_PRIMARY_CATALOGUE_RECORDS' and a['P0']=='PASS_SCOPED_PROVENANCE' and a['checked_bindings']==554 and a['entity_bytes']==1814 and a['network_starts']==1 and a['HTTP_status']==200
for p,h in a['bindings'].items():assert sha(p)==h,p
reg=read('data/metadata/E803_preregistration.json');freeze=read('data/metadata/E803_code_freeze.json');start=read('results/E803/v1/run/start.json')
assert reg['utc']<freeze['utc']<start['utc'] and freeze['qualification_guard_tag']=='E803_qualification_v2'
obs=read('results/E803/v1/manual_metadata_observations.json');assert obs['metadata_read_once_after_terminal_independent_audit'] and obs['characters']==3584 and obs['returned_records']==6 and [r['row'] for r in obs['selected']]==[0,1]
plan=read('results/E803/v1/catalogue_reading/plan.json');assert plan['characters']==3584 and len(plan['chunks'])==1
t,reason=payload(read('results/E803/v1/run/ledger.json'));assert reason is None and t==(R/plan['chunks'][0]['path']).read_text(encoding='utf8') and hashlib.sha256(t.encode()).hexdigest()==plan['payload_sha256']
assert len(list((R/'results/E803/v1/catalogue_reading').glob('view_*.json')))==1
paths=[]
for folder in ['data/raw/external_methods/E803','logs/code_archives/E803_before_qualification_v2']:
 paths += [p.relative_to(R).as_posix() for p in (R/folder).rglob('*') if p.is_file()]
for tag in ['OP_E803_final_audit_v1','E803_read_plan_v1','E803_catalogue_view_000_v1','OP_E803_observations_v1']:
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
 for suffix in ['.log','_guard.json']:paths.append('logs/storage_resume_2026_10_03/'+tag+suffix)
exposure=dict(ordinary_GET_attempts=1,HTTP_responses=1,HTTP_status=200,entity_bytes=1814,raw_source_sha256=sha('data/raw/external_methods/E803/00_entity.bin'),
 source_role='Primary digitizer catalogue metadata DEVELOPMENT only',numFound=6,returned_records=6,
 selected_identifiers=a['analysis']['selected_identifiers'],metadata_reading_chunks=1,metadata_reading_characters=3584,
 first_two_order_not_year_preference=True,fixed_direct_query_family_closed=True,
 metadata_item_or_book_file_or_PDF_image_OCR_native_protected_requests=0,
 original_title_page_or_rule_or_encoder_verified=False,independent_copy_or_pristine_claim=False,
 all_owned_children_ended=True,external_review=False,strict_wire_validation_claimed=False,
 initial_source_free_harness_failure_preserved=True,corrected_qualification_before_source=True)
with (R/'data/metadata/E803_exposure_log.json').open('x',encoding='utf8') as f:json.dump(exposure,f,indent=2);f.write('\n')
note='E803 CLOSED:one fixed Archive catalogue GET/HTTP200/1814completeJSONbytes/6returned records; firsttwo literal JohnWillis lexical IDs metadata1602and1638, no item/file/original rules. Query family closed/no variants. Independent entity child END before parser; final554-binding audit PASS before complete3584-char ledger read once/onechunk.75 finite checks/13 synthetic function drivers/3 real owned-process cases; full2MiB cap exercised, initial synthetic-parent-PID mismatch preserved/corrected pre-source. Actualpipeline1.2290662sec/allchildrenended/guardsclean. Metadata editions/dates separate, fullencoder NOT_READY. Next register exactly two selected item-metadata GETs; no native meaning or historical transmission established.'
print(seal('E803','reports/E803_WILLIS_DIRECT_CATALOGUE_REPORT.md',note,paths,'One fixed primary catalogue response; lexical item leads only, no physical book or historical encoder admission',a['bindings']))
