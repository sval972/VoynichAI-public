from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
a=read('results/E797/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_LITERAL_WORK_METADATA_URL_RECORDS' and a['checked_bindings']==119 and a['actual_network_starts']==2 and a['entity_bytes']==1600
assert all(r['HTTP_status']==200 for r in a['requests']) and a['requests'][0]['analysis']['url_request_ready'] and a['requests'][0]['analysis']['identi_equals_E792_token']
assert a['requests'][1]['analysis']['P2']=='URL_ITEM_SCHEMA_ONLY' and a['requests'][1]['analysis']['P3']=='NOT_READY' and a['URL_destinations_followed']==0
u=read('data/raw/external_methods/E797/01_entity.bin');assert u['URL']=='about:blank'
plan=read('results/E797/v1/metadata_reading/plan.json');assert plan['ready'] and plan['characters']==1299 and len(plan['chunks'])==1
c=plan['chunks'][0];receipt=read('results/E797/v1/metadata_reading/view_000.json');assert receipt['chunk']==c and sha(c['path'])==c['sha256'] and plan['source_index_sha256']==sha(plan['source_index_path'])
text=(R/c['path']).read_text();assert hashlib.sha256(text.encode()).hexdigest()==plan['index_payload_sha256'] and (R/'logs/storage_resume_2026_10_03/E797_metadata_view_00_v1.log').read_text()==text+'\n'
assert json.loads(text)['URL']=='about:blank' and json.loads(text)['metadata']['conten']=='Plut.30.29'
assert datetime.fromisoformat(receipt['utc'])>datetime.fromisoformat(a['utc'])
for tag in ['independent_audit_v1','metadata_prepare_v1','metadata_view_00_v1']:
    g=read(f'logs/storage_resume_2026_10_03/E797_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
x=dict(actual_GETs=2,entity_bytes=1600,metadata_and_ID_match=True,URL_raw='about:blank',URL_P3='NOT_READY',URL_destinations_followed=0,source_role='Work catalogue metadata DEVELOPMENT only',manual_read_after_terminal_audit=True,metadata_reading_characters=1299,metadata_reading_chunks=1,original_page_or_image_reads=0,body_OCR_vocabulary_native_or_protected=False,old_E793_component_query_closed=True,old_E794_failure_unchanged=True,witness_identity=False,old_to_modern_mapping='UNVERIFIED',complete_rules=False,all_owned_children_ended=True,same_agent_not_external_human=True)
with (R/'data/metadata/E797_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/E797_{name}.json')['bindings'])
paths=[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E797').rglob('*') if p.is_file()]
note='E797 CLOSED:2literal GETs/HTTP200/1600completeJSONbytes. Worktitle/find/dmrecord match source pointer STRING607272/file607273.url; identi equals E792_0016/contenPlut.30.29. URL item returns about:blank, P2schema/P3NOT_READY; ZEROdestination/image/body fetch.119-binding independent audit PASS/guards clean/all owned children ended; fixedmetadata read once after audit1chunk/1299chars. Empty descriptions/no folio range, BandiniTomus2 reference+{{55}} role UNVERIFIED. Next separately register primary Bandini catalogue lookup; no blank-URL repair or closed E793 query rescue.'
print(seal('E797','reports/E797_LITERAL_WORK_ENTRY_METADATA_AND_URL_REPORT.md',note,paths,'Matching work metadata plus rejected blank URL lead; no destination/original-page admission',b))
