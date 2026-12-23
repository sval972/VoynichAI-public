from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/E788/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_RECORD_AND_FROZEN_GATES' and a['checked_bindings']==115 and a['actual_network_starts']==4 and a['entity_bytes']==25407
assert a['selected']==['goethesbeziehung00dewi'] and a['requests'][-1]['reason']=='LEAD_OR_UNKNOWN'
g=read('logs/storage_resume_2026_10_03/E788_independent_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/E788_{name}.json')['bindings'])
raw=[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E788').rglob('*') if p.is_file()]
ex=dict(actual_GETs=4,catalogue_queries=3,metadata_items=1,entity_bytes=25407,source_role='Historical catalogue DEVELOPMENT only',PDF_downloads=0,image_views=0,body_or_OCR_downloads=0,native_or_protected_body=False,full_catalogue_exhausted=False,serial_displayed=50,serial_numFound=75,desired_work_or_container='NOT_READY',complete_encoder='NOT_READY',Archive_edition_search_family_closed_by_registered_rule=True,same_agent_separate_implementation=True,external_peer_review=False)
with (R/'data/metadata/E788_exposure_log.json').open('x',encoding='utf8') as f:json.dump(ex,f,indent=2);f.write('\n')
note='E788 CLOSED:3fixedgiven-name/serial/wordpartqueries1/75/1,serialfirst50only;one1896DewischeitGoethestudymetadata LEAD_OR_UNKNOWN.4GET/25407bytes;115bindingseparateauditPASS/guards clean. Desirededition/containerP2NOT_READY/fullencoderNOT_READY. Registeredstop closesArchiveeditionlookupfamily;notabsence/noquerytweaks. Independentprimarysource/witnessrouteneedsnewregistration. NoPDF/body/native/protectedaccess.'
print(seal('E788','reports/E788_MENTZ_GIVEN_NAME_SERIAL_REPORT.md',note,raw,'Bounded final Archive edition lookup; failed target identity and closed query family preserved',b))
