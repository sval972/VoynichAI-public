from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/E793/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_COMPONENT_METADATA_RECORDS' and a['checked_bindings']==98 and a['actual_network_starts']==1 and a['entity_bytes']==661 and a['component_lookup_closed_no_lead']
r=a['requests'][0];assert r['HTTP_status']==200 and r['analysis']['selected_record_index'] is None and r['analysis']['records'][0]['identi']=='IT:FI0100_Plutei_30.29'
for p in ['results/E793/v1/run/01_plan.json','results/E793/v1/run/metadata_gate.json','results/E793/v1/run/01_network_start.json','data/raw/external_methods/E793/01_entity.bin']:assert not (R/p).exists()
g=read('logs/storage_resume_2026_10_03/E793_independent_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
x=dict(actual_GETs=1,max_GETs=2,entity_bytes=661,component_lookup_family_closed=True,conditional_metadata='NOT_RUN_NO_LITERAL_IDENTIFIER_LEAD',catalogue_only_DEVELOPMENT=True,query_ledger_read_after_terminal_independent_audit=True,conditional_metadata_manual_reading='NOT_RUN',returned_parent_not_component=True,matching_behavior='UNKNOWN_CAUSE_NO_REPAIR',manuscript_body_OCR_vocabulary_or_image_requests=0,native_or_protected_body=False,old_to_modern_mapping='UNVERIFIED',witness_identity=False,complete_rules=False,all_owned_children_ended=True)
with (R/'data/metadata/E793_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/E793_{name}.json')['bindings'])
paths=[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E793').rglob('*') if p.is_file()]
note='E793 CLOSED:one GET/HTTP200/661 complete JSON bytes; exact component-ID query returns parent IT:FI0100_Plutei_30.29/pointer607275, not _0016. Literal gate rejects, NO_QUALIFIED_COMPONENT; conditional metadata NOT_RUN, registered stop closes component-ID lookup without variants/absence inference. 98-binding audit PASS/guards clean/all owned children ended. Matching semantics UNKNOWN; E792 contents lead remains. No manuscript/image/native/protected body. Next separately register parent compound-structure readiness hypothesis; incomplete method signature explicitly unresolved.'
print(seal('E793','reports/E793_COMPONENT_IDENTIFIER_METADATA_REPORT.md',note,paths,'Negative literal component lookup; conditional metadata unexecuted, no body or witness claim',b))
