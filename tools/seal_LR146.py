from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
a=read('results/LR146/v1/independent_audit.json')
assert a['status']=='PASS_SCOPED_ZDB_GATEWAY_RECORD' and a['checked_bindings']==184 and a['anchors']==3
assert a['gates']==dict(P1='NOT_READY',P2='NOT_READY_OR_UNKNOWN',P3='OPERATIVE_RULES_NOT_READY')
for p,h in a['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
d=read('literature/notes/LR146/manual_record_observations.json')
assert d['manual_refusal_observed'] and d['manual_stop_without_retry'] and not d['readable']
assert d['automated_shared_stop_pattern_did_not_match_plain_Access_Denied']
paths=[]
for tag in ['OP_LR146_manual_observations_v1','OP_LR146_evidence_freeze_v1','OP_LR146_final_audit_v1']:
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
 for suffix in ['.log','_guard.json']:paths.append('logs/storage_resume_2026_10_03/'+tag+suffix)
exposure=dict(managed_calls=1,search_queries=0,pointer_follows=0,ordinary_GETs=0,
 supplied_line_labels=list(range(13)),source_role='Constructed-root documentary DEVELOPMENT; denial only',
 denial_observed=True,HTTP_status='UNKNOWN',automated_shared_stop_matched=False,
 manual_refusal_stop=True,gates=a['gates'],anchors=3,scoped_gateway_closed=True,
 raw_managed_return_not_origin_wire=True,absence_or_first_use_or_independence_proof=False,
 PDF_or_image_or_OCR_or_original_rules_or_native_or_protected_reads=0,
 all_owned_stages_ended=True,external_review=False)
with (R/'data/metadata/LR146_exposure_log.json').open('x',encoding='utf8') as f:json.dump(exposure,f,indent=2);f.write('\n')
b={}
for name in ['preregistration','code_freeze']:b.update(read('data/metadata/LR146_'+name+'.json')['bindings'])
paths += [p.relative_to(R).as_posix() for p in (R/'literature/notes/LR146').glob('*') if p.is_file()]
note='LR146 CLOSED: one constructed ZDB root managed open returned explicit Access Denied/Anubis; no retry, query, pointer follow or catalogue/rule admission. P1NOT_READY/P2NOT_READY_OR_UNKNOWN. Shared automated pattern did not match plain denial; explicit manual refusal/readable=false stopped scope. 34 finite controls/eight prepare-final drivers/184 binding audit/three anchors; guards clean. Missing Mentz1912 and serial57/67 remain unresolved; denied gateway closed, no library absence claim.'
print(seal('LR146','reports/LR146_ZDB_GATEWAY_REPORT.md',note,paths,'One denied gateway representation only; no catalogue availability, edition or operative-rule evidence',b))
