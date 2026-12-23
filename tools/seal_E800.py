from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
a=read('results/E800/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_PDF_ADMISSION_RECORDS' and a['checked_bindings']==623 and a['P1']=='CHECKSUM_RETAINED_PDF_ENTITY_ONLY' and a['P2']=='CONTAINER_ONLY' and a['P3']=='WORK_IDENTITY_UNREAD' and a['entity_bytes']==3956716 and a['page_count']==41 and a['local_network_starts']==1
assert a['source_sha256']=='dc10689a0cd8d2114b080ed16042d00c745a5eb4a7410fe24d6a98597ebcc4d7'
for p,h in a['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
q=read('results/E800/v1/qualification_v3.json');assert q['case_count']==38 and len(q['actual_synthetic_worker_entity_final_drivers'])==8
for tag in ['OP_E800_final_audit_v1']:
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
f=read('results/E800/v1/final_supervisor.json');assert f['child_ended'] and not f['timeout'] and f['returncode']==0
exposure=dict(source_role='Historical printed-source container admission only; work identity UNREAD',actual_direct_GETs=1,status=200,entity_bytes=3956716,entity_sha256=a['source_sha256'],external_expected_entity_digest=None,container_pages=41,old_managed_pages=41,count_equality_not_identity_proof=True,text_extraction=0,page_geometry_or_render_or_image_views=0,incidental_pdfinfo_metadata_first_eight_lines_surfaced=True,no_work_or_author_or_date_adopted_from_container_metadata=True,original_manuscript_or_native_or_protected_body=False,P0=a['P0'],P1=a['P1'],P2=a['P2'],P3=a['P3'],qualified_version='v3',v1_failure_v2_v3_corrections_before_source=True,all_owned_children_ended=True,external_review=False,language_key_translation=False)
with (R/'data/metadata/E800_exposure_log.json').open('x',encoding='utf8') as f:json.dump(exposure,f,indent=2);f.write('\n')
b={}
for name in ['preregistration','code_freeze']:b.update(read('data/metadata/E800_'+name+'.json')['bindings'])
paths=[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E800').glob('*') if p.is_file()]
for folder in ['logs/code_archives/E800_before_qualification_v2','logs/code_archives/E800_before_qualification_v3']:paths += [p.relative_to(R).as_posix() for p in (R/folder).glob('*') if p.is_file()]
for suffix in ['.log','_guard.json']:paths.append('logs/storage_resume_2026_10_03/OP_E800_final_audit_v1'+suffix)
note='E800 CLOSED:one literalMGHGET/HTTP200/3956716completePDFbytes/SHA256dc10689a…/declaredlengthmatch, separateentityauditENDED BEFORE strictpypdf/pdfinfo. Both41unencryptedpages=oldmetadata41 only; P1retainedentity/P2CONTAINER_ONLY/P3WORK_IDENTITY_UNREAD.623bindingauditPASS/allownedchildrenended/guards clean/acq4.890333sec. V1syntheticCRLFfailure and v2guard-wiring gap corrected/preserved beforedata, v3 38checks/eightactualworker-finaldrivers/threeownedprocesscases; finite/notuniversalwireproof. Zero text/render/pageviews/native/protectedbody. No externalexpectedentitydigest/authenticity or historicalidentity/rules proof. Next separatelyregister fixedfrontmatter identity viewing.'
print(seal('E800','reports/E800_LITERAL_MGH_PDF_ADMISSION_REPORT.md',note,paths,'Complete literal-source entity and container only; historical work identity unread',b))
