from pathlib import Path
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
a=read('results/LR147/v1/independent_audit.json');d=read('literature/notes/LR147/observations.json')
assert a['status']=='PASS_SCOPED_LITERAL_KASSEL_POINTER' and a['checked_bindings']==232
assert a['decision']['P1']=='LITERAL_PDF_POINTER_ONLY' and not a['source_admitted'] and d['managed_failure']=='(403) Forbidden'
assert d['refused_PDF_route_closed_no_direct_GET_or_alternate_tool']
for p,h in a['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
paths=[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR147').glob('*') if p.is_file()]
paths += [p.relative_to(R).as_posix() for p in (R/'logs/code_archives/LR147_before_qualification_v2').glob('*') if p.is_file()]
for tag in ['OP_LR147_observations_v1','OP_LR147_evidence_freeze_v1','OP_LR147_final_audit_v1']:
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
 for suffix in ['.log','_guard.json']:paths.append('logs/storage_resume_2026_10_03/'+tag+suffix)
exposure=dict(managed_clicks=1,searches_or_reopens_or_followups_or_GETs=0,source_role='Prior-catalogue-exposed documentary DEVELOPMENT; failed PDF pointer only',
 prior_EPUB_failure_unchanged=True,failed_PDF_route_closed=True,managed_reported_failure='(403) Forbidden',origin_HTTP_status_not_independently_acquired=True,
 literal_pointer=a['decision']['pointer'],exact_URI_occurrences=1,signature_preserved_no_regeneration=True,
 source_or_rules_admitted=False,PDF_image_OCR_native_protected_reads=0,all_owned_stages_ended=True,
 v1_qualification_failed_before_source=True,v2_qualification_passed_before_source=True,external_review=False)
with (R/'data/metadata/LR147_exposure_log.json').open('x',encoding='utf8') as f:json.dump(exposure,f,indent=2);f.write('\n')
b={}
for name in ['preregistration','code_freeze']:b.update(read('data/metadata/LR147_'+name+'.json')['bindings'])
note='LR147 CLOSED:one recorded Kassel PDF link8 click supplied exact Google PDF pointer but (403) Forbidden. P1pointer-only/P2sourceNOT_ADMITTED/P3rulesNOT_READY. No GET/retry/alternate tool; refused route closed, old EPUB failure/page-count conflict/separate Kassel-Wolfenbuettel layers preserved. Pre-source v1 delimiter qualification failure retained; v2 19 controls/nine actual drivers/232-binding separate audit PASS, guards clean. No manuscript-form control or native meaning admitted; latest37%remaining/63%used, continue allowance goal.'
print(seal('LR147','reports/LR147_KASSEL_LITERAL_PDF_POINTER_REPORT.md',note,paths,'Failed literal PDF pointer only; no source bytes, images, rule or physical-copy admission',b))
