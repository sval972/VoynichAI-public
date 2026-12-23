from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/E787/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_RECORD_AND_FROZEN_GATES' and a['checked_bindings']==112 and a['actual_network_starts']==5 and a['entity_bytes']==310051
assert all(x['reason']=='LEAD_OR_UNKNOWN' for x in a['requests'] if x['kind']=='metadata')
g=read('logs/storage_resume_2026_10_03/E787_independent_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/E787_{name}.json')['bindings'])
raw=[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E787').rglob('*') if p.is_file()]
ex=dict(actual_GETs=5,catalogue_queries=3,metadata_items=2,entity_bytes=310051,source_role='Public historical catalogue DEVELOPMENT only',PDF_downloads=0,image_views=0,body_or_OCR_downloads=0,native_or_protected_body=False,full_catalogue_exhausted=False,broad_creator_displayed=50,broad_creator_numFound=99,desired_work_or_container='NOT_READY',complete_encoder='NOT_READY',same_agent_separate_implementation=True,external_peer_review=False)
with (R/'data/metadata/E787_exposure_log.json').open('x',encoding='utf8') as f:json.dump(ex,f,indent=2);f.write('\n')
note='E787 CLOSED:3fixedcataloguequeries returned2/99/0; broadcreatorfirst50only.2literalKaeding1898copies selectedasleads, neitherMentz1912norDresdencontainer.5GET/310051entitybytes;112bindingindependentauditPASS/guards clean. DesiredsourceP2NOT_READY/fullencoderNOT_READY; noPDF/body/native/protectedbody. Negativequeryscopesclosed, notarchiveabsence. Nextseparatelyregistergiven-name/title-onlyroute;57/67unresolved.'
print(seal('E787','reports/E787_MENTZ_ARCHIVE_LOCATOR_REPORT.md',note,raw,'Bounded catalogue metadata only; failed target identity preserved; no full search or historical truth certification',b))
