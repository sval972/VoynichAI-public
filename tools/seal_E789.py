from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/E789/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_SINGLE_ATTEMPT_RECORDS' and a['checked_bindings']==29 and a['actual_network_starts']==1 and a['entity_bytes']==1577 and a['HTTP_status']==200
assert a['gates']['row_count']==13 and [r['index'] for r in a['gates']['rows'] if r['label_lead']]==[9]
g=read('logs/storage_resume_2026_10_03/E789_independent_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/E789_{name}.json')['bindings'])
x=dict(actual_GETs=1,entity_bytes=1577,collection_rows=13,matching_label_indices=[9],source_role='Unauthenticated collection-list catalogue DEVELOPMENT only',followup_requests=0,item_body_image_or_vocabulary_requests=0,native_or_protected_body=False,witness_identity=False,public_access='SUCCESS_FOR_ONE_REQUEST_CLIENT_TIME_ONLY',tenant_version='UNKNOWN',schema_was_hypothesis=True,all_raw_fields_order_duplicates_preserved=True,aliases_and_paths_not_followed=True,source_JSON_pointer_for_lead='/9')
with (R/'data/metadata/E789_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
paths=[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E789').rglob('*') if p.is_file()]
note='E789 CLOSED:oneexactunauthGET/HTTP200applicationJSON/1577completebytesSHA6fbe6a61…/13collectionrecords. Index9Plutei/alias/plutei/secondary_aliaspluteiliteralLEADonly,nofollowupsorwitnessidentity. P1completeJSON/P2schema/P3label,29bindingindependentauditPASS/guards clean/ownedchildrenended.26body/30HTTP/13label/3actualprocesscontrols;oldretentionbyhash/nouniversalwireproof. Nextseparatelyregisterfieldmetadatausingvalidatedliteralcandidate,noitem/text/image/vocabulary. FullencoderNOT_READY/nativeholdoutsclosed.'
print(seal('E789','reports/E789_CONTENTDM_COLLECTION_LIST_READINESS_REPORT.md',note,paths,'One successful bounded collection-list attempt; literal collection lead only, no witness or permanent public-access/version claim',b))
