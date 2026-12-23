from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
a=read('results/E799/v1/independent_audit_v2.json');assert a['status']=='PASS_ADDITIVE_FAILURE_PRESERVATION' and a['P0']=='PARTIAL_NEGATIVE_FINAL_BRANCH_NOT_QUALIFIED_BEFORE_SOURCE' and a['checked_bindings']==114 and a['original_final_checker_unrun'] and a['local_library_request_attempts']==1 and a['HTTP_responses']==a['retained_entity_bytes']==a['parsers_or_renderers_or_views']==0
for p,h in a['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
g=read('logs/storage_resume_2026_10_03/E799_failure_preservation_v2_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
exposure=dict(source_role='Historical catalogue acquisition attempt; no source entity admitted',local_library_request_attempts=1,verified_HTTP_responses=0,server_delivered_GET_count='UNKNOWN',retained_entity_bytes=0,PDF_or_original_page_views=0,actual_source_PDF_parsers=0,actual_source_renderers=0,text_extraction=0,native_or_protected_body=False,all_owned_children_ended=True,P0=a['P0'],original_final_checker_unrun=True,additive_v2_post_result_not_repair=True,local_error='PermissionError10013',no_retry_or_bypass=True,full_encoder='NOT_READY',language_key_or_translation=False)
with (R/'data/metadata/E799_exposure_log.json').open('x',encoding='utf8') as f:json.dump(exposure,f,indent=2);f.write('\n')
b={}
for name in ['preregistration','code_freeze']:b.update(read('data/metadata/E799_'+name+'.json')['bindings'])
paths=[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E799').rglob('*') if p.is_file()]
note='E799 CLOSED:one local library request attempt blocked by PermissionError10013 before HTTP/bytes; server deliveryUNKNOWN. P1NOT_READY/P2UNKNOWN, zero PDF/parsers/render/views/no retry or escalation. Frozen entity checker passes limited provenance, but original final checker UNRUN/missing qualified negative branch: P0PARTIAL_NEGATIVE_FINAL_BRANCH_NOT_QUALIFIED_BEFORE_SOURCE. Additive post-resultv2 failure-preservationPASS/114bindings/11controls does not repair old qualification.128pre-source controls/four actual source-free process cases; guards clean/allownedchildrenended/1.417535sec. E798 metadata conflict remains unresolved; no historical/native/protected evidence admitted.'
print(seal('E799','reports/E799_BANDINI_SCAN_FRONTMATTER_IDENTITY_REPORT.md',note,paths,'Stopped infrastructure branch preserved with explicit frozen-final qualification gap; no source identity finding',b))
