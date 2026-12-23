from pathlib import Path
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
from tools.LR148_reference import text,anchor
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
a=read('results/LR148/v1/independent_audit.json');d=read('literature/notes/LR148/observations.json')
assert a['status']=='PASS_SCOPED_WILLIS_SEARCH_RECORDS' and a['checked_bindings']==191 and a['decision']['P1']=='NOT_READY' and a['decision']['selected']==[] and a['opens']==0
assert len(a['decision']['parser']['candidates'])==25 and len(d['incidental_leads'])==2
for p,h in a['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
s,w=text(read('literature/notes/LR148/00_return.json')['tool_result'])
for v in d['incidental_leads']:
 x=v['URL_span'];assert anchor(s,x['literal'],x['start'])==x and v['does_not_repair_formal_gate']
paths=[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR148').glob('*') if p.is_file()]
for tag in ['OP_LR148_observations_v1','OP_LR148_evidence_freeze_v1','OP_LR148_final_audit_v1']:
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
 for suffix in ['.log','_guard.json']:paths.append('logs/storage_resume_2026_10_03/'+tag+suffix)
x=dict(managed_search_calls=1,queries=2,candidate_headers=25,formal_selected=[],opens_GETs_downloads_PDF_images_OCR_native_protected=0,
 source_role='Search-metadata documentary DEVELOPMENT; no source or rule admission',
 incidental_Folger_search_leads=d['incidental_leads'],does_not_repair_closed_selector=True,
 E802_proposal_rejected_before_registration_or_request=True,
 all_owned_stages_ended=True,external_review=False)
with (R/'data/metadata/LR148_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
b={}
for name in ['preregistration','code_freeze']:b.update(read('data/metadata/LR148_'+name+'.json')['bindings'])
note='LR148 CLOSED:two fixed Willis source-discovery queries/one managed call/25 headers/zero eligible or selected/zero opens. P1NOT_READY/source and rules unadmitted. Frozen direct-catalogue host/title selector excludes two incidental Folger exhibition leads reporting STC25744a/digital images; leads retained without gate repair or edition/authorship adoption. 25 finite controls/nine prepare-evidence-final drivers/191-binding separate audit PASS/guards clean. E802 duplicate museum proposal rejected unregistered/zero requests after E768 history review. Next first literal Folger exhibition needs history lookup/new registration.'
print(seal('LR148','reports/LR148_WILLIS_CONTROL_SOURCE_DISCOVERY_REPORT.md',note,paths,'Search-only source discovery; closed selector with incidental unverified institutional exhibition leads',b))
