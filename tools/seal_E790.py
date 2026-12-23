from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/E790/v1/independent_audit.json')
assert a['status']=='PASS_SCOPED_FIELD_QUERY_RECORDS' and a['checked_bindings']==136 and a['actual_network_starts']==3 and a['entity_bytes']==3688
assert [x['HTTP_status'] for x in a['requests']]==[200]*3
assert a['requests'][0]['analysis']['field_count']==22 and a['requests'][0]['analysis']['title_field_indices']==[2]
assert all(x['analysis']['returned_records']==0 and x['analysis']['P3']=='NO_QUALIFIED_LOCATOR' for x in a['requests'][1:])
g=read('logs/storage_resume_2026_10_03/E790_independent_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/E790_{name}.json')['bindings'])
x=dict(actual_GETs=3,entity_bytes=3688,field_rows=22,title_field_index=2,query_returned_records=[0,0],catalogue_only_DEVELOPMENT=True,no_item_body_OCR_vocabulary_or_image=True,native_or_protected_body=False,old_to_modern_locator_mapping='UNVERIFIED',witness_identity=False,all_raw_fields_order_types_duplicates_preserved=True,all_owned_children_ended=True)
with (R/'data/metadata/E790_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
paths=[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E790').rglob('*') if p.is_file()]
note='E790 CLOSED: three exact GETs/HTTP200/3688 complete JSON bytes; 22 fields, unique title row2. Both fixed title queries return zero records/total0, P3 NO_QUALIFIED_LOCATOR, not manuscript absence. Separate Segnatura/subjec observed at row12, no item/body/image followup. 136-binding independent audit PASS, seven synthetic driver cases, guards clean/all owned children ended. Old-to-modern mapping UNVERIFIED/full encoder NOT_READY/holdouts closed. Next separately register final bounded shelfmark-field lookup; no silent query repair.'
print(seal('E790','reports/E790_PLUTEI_FIELD_AND_FIXED_LOCATOR_REPORT.md',note,paths,'Three bounded catalogue requests; negative title queries, no witness or permanent access/version claim',b))
