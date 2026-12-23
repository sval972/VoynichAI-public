from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
a=read('results/E799/v1/independent_audit_v2.json');v=read('results/E799/v1/post_close_preservation_addendum_v3.json')
assert a['P0']=='PARTIAL_NEGATIVE_FINAL_BRANCH_NOT_QUALIFIED_BEFORE_SOURCE' and a['original_final_checker_unrun'] and a['local_library_request_attempts']==1 and a['HTTP_responses']==a['retained_entity_bytes']==a['parsers_or_renderers_or_views']==0
assert v['status']=='PASS_ADDITIVE_POST_CLOSE_PRESERVATION' and not v['original_v2_fresh_all_bindings_pass'] and set(v['changed_original_binding'])=={'logs/storage_resume_2026_10_03/E799_failure_preservation_v2.log'}
for p,h in v['final_hashes'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
for tag in ['E799_failure_preservation_v2','OP_E799_post_close_v3']:
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
exposure=dict(source_role='Historical catalogue acquisition attempt; no source entity admitted',local_library_request_attempts=1,verified_HTTP_responses=0,server_delivered_GET_count='UNKNOWN',retained_entity_bytes=0,PDF_or_original_page_views=0,actual_source_PDF_parsers=0,actual_source_renderers=0,text_extraction=0,native_or_protected_body=False,all_owned_children_ended=True,P0=a['P0'],original_final_checker_unrun=True,original_v2_fresh_all_bindings_pass=False,additive_v3_post_close_not_protocol_repair=True,local_error='PermissionError10013',no_retry_or_bypass=True,full_encoder='NOT_READY',language_key_or_translation=False)
with (R/'data/metadata/E799_exposure_log.json').open('x',encoding='utf8') as f:json.dump(exposure,f,indent=2);f.write('\n')
b={}
for name in ['preregistration','code_freeze']:b.update(read('data/metadata/E799_'+name+'.json')['bindings'])
paths=[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E799').rglob('*') if p.is_file()]
for tag in ['OP_E799_seal_v1','OP_E799_post_close_v3']:
    for suffix in ['.log','_guard.json']:paths.append('logs/storage_resume_2026_10_03/'+tag+suffix)
note='E799 CLOSED:one local library request attempt blocked by PermissionError10013 before HTTP/bytes; server deliveryUNKNOWN. P1NOT_READY/P2UNKNOWN, zero PDF/parsers/render/views/no retry or escalation. Original final checker UNRUN/missing qualified negative branch: P0PARTIAL_NEGATIVE_FINAL_BRANCH_NOT_QUALIFIED_BEFORE_SOURCE. Additive post-resultv2 failure-preservation114bindings/11controls does not repair qualification; v3 post-close correction freshly hashes exactlyone live-log discrepancy, originalv2alone notfreshpass/failedsealpreserved.128pre-source controls/four actual source-free process cases; guards clean/allownedchildrenended/1.417535sec. E798 metadata ambiguity unresolved; no historical/native/protected evidence admitted.'
print(seal('E799','reports/E799_BANDINI_SCAN_FRONTMATTER_IDENTITY_REPORT.md',note,paths,'Stopped infrastructure branch, frozen-final gap and original v2 live-log hash failure preserved; no source identity finding',b))
