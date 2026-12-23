from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/E785/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_TEXT_RECORDS' and a['complete_sweep'] and a['completed_receipts']==516 and a['retained_text_bytes']==1293046 and a['candidates']==[317]
g=read('logs/storage_resume_2026_10_03/E785_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/E785_{name}.json')['bindings'])
v=dict(known_script_embedded_text_attempt_pages=list(range(1,517)),completed_receipts=516,retained_text_bytes=1293046,empty_outputs=8,new_prior_unviewed_machine_attempt_pages=list(range(11,517)),prior_visual_pages_reexposed_as_text=list(range(1,11)),whole_journal_machine_exposure=True,target_only_exposure=False,source_role='Full Toronto Hermes derivative embedded layer DEVELOPMENT',candidate_PDF_pages=[317],printed_page_identity_unverified=True,image_views=0,new_visual_pages=0,network_requests=0,native_or_protected_body=False,independent_historical_witness=False,OCR_accuracy_certified=False,article_printed_body_visually_read=False)
with (R/'data/metadata/E785_exposure_log.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
note='E785 CLOSED:onefull516pageknown-scriptjournalembedded-layer sweep/516receipts/1,293,046bytes/8emptyoutputs, solefrozenstandaloneARSNOTARIAcandidatePDF317. No printed303/offset/articlecompleteness inference; noisyOCRretained.22locator/3selection/orderedfailstop/10UTF8capcontrols+3installedsyntheticAPIchecksPASS;26bindingindependentstoredtextauditPASS/guards clean. EntirejournalmachineDEVELOPMENTexposure explicit,0newimages/network/native/protectedbody. Nextregisterfixedarticlevisualwindow.'
print(seal('E785','reports/E785_HERMES_EMBEDDED_TEXT_LOCATOR_REPORT.md',note,[],'Complete known-script embedded-layer locator only; provisional candidate317',b))
