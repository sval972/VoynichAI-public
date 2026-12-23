from pathlib import Path
from datetime import datetime,timezone
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/E792/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_DESCRIPTIVE_METADATA_RECORDS' and a['checked_bindings']==80 and a['actual_network_starts']==1 and a['entity_bytes']==3003 and a['HTTP_status']==200
assert a['analysis']['P3']=='EXACT_LOCATOR_METADATA_ONLY' and a['analysis']['dmrecord_relation']['equals_requested_pointer']
for tag in ['independent_audit_v1','manual_reading_v1']:
    g=read(f'logs/storage_resume_2026_10_03/E792_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
v=read('data/raw/external_methods/E792/00_entity.bin');parts=v['source'].split('|');assert len(parts)==18 and parts[15]=='XVII. Aristotelis Ars Notaria; Aristoteles; {IT:FI0100_Plutei_30.29_0016}'
assert [p.split('.')[0] for p in parts]==['I','II','III','IV','VII','VI','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','V','VI']
observation=dict(utc=datetime.now(timezone.utc).isoformat(),source_JSON_pointer='/source',raw_pipe_entry_count=18,raw_target_entry_index=15,raw_target_entry=parts[15],braced_identifier='{IT:FI0100_Plutei_30.29_0016}',displayed_numerals=[p.split('.')[0] for p in parts],duplicate_VI_not_corrected=True,catalogue_work_lead_only=True,old_to_modern_mapping='UNVERIFIED',Aristotle_authorship='UNESTABLISHED',manuscript_content_unread=True,complete_rules=False,observer='Same agent, not external human reading')
with (R/'results/E792/v1/manual_observations.json').open('x',encoding='utf8') as f:json.dump(observation,f,indent=2);f.write('\n')
x=dict(actual_GETs=1,entity_bytes=3003,descriptive_catalogue_only_DEVELOPMENT=True,selected_scalar_fields_read=read('results/E792/v1/manual_field_reading.json')['fields_read'],manual_read_after_terminal_audit=True,all_raw_fields_order_types_empty_structures_preserved=True,manuscript_body_OCR_vocabulary_or_image_requests=0,native_or_protected_body=False,old_to_modern_mapping='UNVERIFIED',witness_identity=False,complete_rules=False,all_owned_children_ended=True)
with (R/'data/metadata/E792_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/E792_{name}.json')['bindings'])
paths=[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E792').rglob('*') if p.is_file()]
note='E792 CLOSED:one descriptive metadata GET/HTTP200/3003 complete JSON bytes; Plut.30.29/dmrecord string607275 matches requested integer. Catalogue source explicitly lists XVII. Aristotelis Ars Notaria, braced identifier IT:FI0100_Plutei_30.29_0016 at raw entry15 of18. Irregular order/duplicateVI preserved; no manuscript/body/image. 80-binding audit PASS/post-terminal scalar reading/guards clean/all owned children ended. Stronger catalogue lead only: old-to-modern mapping UNVERIFIED/Aristotle authorship unestablished/full encoder NOT_READY. Next separately register bounded literal component-identifier metadata lookup.'
print(seal('E792','reports/E792_PLUT3029_DESCRIPTIVE_METADATA_REPORT.md',note,paths,'One descriptive catalogue response plus bounded post-audit field reading; no witness content or rule admission',b))
