from pathlib import Path
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
a=read('results/LR149/v1/independent_audit.json');d=read('literature/notes/LR149/manual_record_observations.json')
assert a['status']=='PASS_SCOPED_FOLGER_EXHIBITION_RECORD' and a['checked_bindings']==219 and a['anchors']==5 and a['gates']==dict(P1='UNKNOWN',P2='NOT_READY_OR_UNKNOWN',P3='OPERATIVE_RULES_NOT_READY')
assert d['partial_coverage'] and d['reported_lines']==226 and d['provided_line_labels']==list(range(170)) and d['missing_reported_lines']==list(range(170,226)) and d['stop_without_remainder_or_retry']
assert not d['explicit_copy_identifier'] and not d['copy_digital_context'] and not d['original_manuscript_or_rules_read']
for p,h in a['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
paths=[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR149').glob('*') if p.is_file()]
for tag in ['OP_LR149_observations_v1','OP_LR149_evidence_freeze_v1','OP_LR149_final_audit_v1']:
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
 for suffix in ['.log','_guard.json']:paths.append('logs/storage_resume_2026_10_03/'+tag+suffix)
x=dict(managed_opens=1,searches_followups_remainders_GETs_downloads_PDF_images_OCR_native_protected=0,
 source_role='Prior-search-exposed institutional exhibition documentary DEVELOPMENT; partial representation',
 reported_lines=226,provided_line_labels=list(range(170)),missing_reported_lines=list(range(170,226)),
 copy_metadata_or_pointer_verified=False,earlier_search_claims_not_promoted=True,
 P0=a['P0'],gates=a['gates'],all_owned_stages_ended=True,external_review=False)
with (R/'data/metadata/LR149_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
b={}
for name in ['preregistration','code_freeze']:b.update(read('data/metadata/LR149_'+name+'.json')['bindings'])
note='LR149 CLOSED:one first Folger exhibition open reports226lines/provides0–169only/56missing, before Willis copy item. Intro Willis1602 only, no STC25744a/own digital pointer supplied. P1UNKNOWN/P2NOT_READY_OR_UNKNOWN/rulesNOT_READY; no remainder/retry/follow-up, earlier search claims not promoted. 20 finite controls/ten prepare-final drivers/219-binding separate audit/five spans PASS; guards clean. Known-source executable encoder and native semantic/physical anchors remain missing; no historical transmission or translation claim.'
print(seal('LR149','reports/LR149_FOLGER_WILLIS_EXHIBITION_REPORT.md',note,paths,'Partial institutional exhibition representation only; no target copy/pointer or original source admission',b))
