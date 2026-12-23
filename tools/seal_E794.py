from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/E794/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_STRUCTURE_RECORDS' and a['checked_bindings']==87 and a['actual_network_starts']==1 and a['entity_bytes']==15377 and a['HTTP_status']==200 and a['analysis']['P2']=='TREE_NOT_READY' and not a['analysis']['complete_index']
p=read('results/E794/v1/index_reading/plan.json');assert not p['ready'] and p['reason']=='SCHEMA_NOT_READY' and p['chunks']==[] and not list((R/'results/E794/v1/index_reading').glob('view_*.json'))
for tag in ['independent_audit_v1','index_readiness_v1']:
    g=read(f'logs/storage_resume_2026_10_03/E794_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
x=dict(actual_GETs=1,entity_bytes=15377,structure_metadata_only_DEVELOPMENT=True,P1='COMPLETE_JSON_ENTITY_ONLY',P2='TREE_NOT_READY',P3='NOT_READY',failure_condition_not_diagnosed=True,manual_page_or_node_label_reading='NOT_RUN_SCHEMA_GATE',reading_chunks=0,index_resource_stop_frozen_before_data=True,signature='EXPLICIT_OPERATIONAL_HYPOTHESIS',no_provider_format_invalidity_or_absence_claim=True,manuscript_body_OCR_vocabulary_or_image_requests=0,native_or_protected_body=False,witness_identity=False,old_to_modern_mapping='UNVERIFIED',complete_rules=False,all_owned_children_ended=True)
with (R/'data/metadata/E794_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/E794_{name}.json')['bindings'])
paths=[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E794').rglob('*') if p.is_file()]
note='E794 CLOSED:one hypothesized structure GET/HTTP200/15377 complete JSON bytes. Frozen tree schema/resource gate NOT_READY, no complete index admitted; post-audit reading plan SCHEMA_NOT_READY/zerochunks, no labels or images read. 87-binding independent provenance audit PASS/all owned children ended/guards clean. Not provider-format invalidity/manuscript absence. Original raw/frozen parser unchanged; E793 stays closed. Next separately register local path/key/type/length diagnostic before any new extractor; full encoder NOT_READY/holdouts closed.'
print(seal('E794','reports/E794_PARENT_COMPOUND_STRUCTURE_REPORT.md',note,paths,'Complete retained JSON, failed frozen tree readiness; zero index views or image/body admission',b))
