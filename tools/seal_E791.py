from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/E791/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_FINAL_SHELFMARK_LOOKUP' and a['checked_bindings']==102 and a['actual_network_starts']==2 and a['entity_bytes']==1230 and a['qualified_lead'] and not a['fixed_locator_lookup_family_closed']
assert all(d['status']==200 and d['analysis']['returned_records']==1 and d['analysis']['records'][0]['pointer']==607275 for d in a['requests'])
g=read('logs/storage_resume_2026_10_03/E791_independent_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/E791_{name}.json')['bindings'])
rows=[read(f'data/raw/external_methods/E791/{i:02d}_entity.bin')['records'][0] for i in (0,1)]
assert rows[0]==rows[1] and len(rows[0]['relati'].encode('utf8'))>100
x=dict(actual_GETs=2,entity_bytes=1230,query_records=[1,1],same_record_not_independent_witnesses=True,literal_pointer=607275,literal_collection='/plutei',literal_shelfmark='Plut.30.29',catalogue_only_DEVELOPMENT=True,no_item_body_OCR_vocabulary_or_image=True,native_or_protected_body=False,old_to_modern_mapping='UNVERIFIED',witness_identity=False,raw_relati_UTF8_bytes=len(rows[0]['relati'].encode('utf8')),provider_100_byte_limit_mismatch='CAUSE_UNKNOWN_RAW_UNTRUNCATED',fixed_locator_lookup_family_closed=False,all_owned_children_ended=True)
with (R/'data/metadata/E791_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
paths=[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E791').rglob('*') if p.is_file()]
note='E791 CLOSED: two fixed shelfmark-field GETs/HTTP200/1230 complete JSON bytes; both return same Plut.30.29 /plutei pointer607275, title Hugonis Satiliensis geomantia et alia aliorum opera. Modern-locator METADATA_LEAD_ONLY, not Rose witness or independent copies. 102-binding audit PASS/guards clean/all owned children ended. relati exceeds provider documented100-byte field limit: raw intact/cause UNKNOWN. Mapping UNVERIFIED/full encoder NOT_READY/holdouts closed. Next separately register one descriptive metadata identity request; no image/body followup.'
print(seal('E791','reports/E791_FINAL_SHELF_MARK_METADATA_REPORT.md',note,paths,'Two metadata queries identify one modern shelfmark record; no historical witness or rules identity',b))
