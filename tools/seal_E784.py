from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/E784/v1/independent_audit_v2.json');assert a['status']=='PASS_ADDITIVE_SCOPED_MECHANICAL_RECORD' and a['P0']=='PARTIAL_EARLY_RENDER_AUDIT_ORDERING' and a['checked_bindings']==62 and len(a['views'])==10 and a['pagecount']==516
g=read('logs/storage_resume_2026_10_03/E784_final_audit_v2_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['preregistration','code_freeze','execution_addendum_v2']:b.update(read(f'data/metadata/E784_{name}.json')['bindings'])
b.update(read('results/E784/v1/observation_freeze.json')['bindings'])
v=dict(ordinary_GETs=2,normal_delivery_redirects=1,PDF_downloads=1,PDF_bytes=24674631,container_pages=516,metadata_imagecount_claim=520,PDF_pages_viewed=list(range(1,11)),image_view_attempts=10,repeated_views=0,new_distinct_historical_pages=10,explicit_bodytext_extractions=0,OCR_runs=0,article_body_read=False,native_or_protected_body=False,source_role='Separate Toronto derivative historical DEVELOPMENT',printed_title_year='1874',catalogue_year='1886',date_conflict_cause='UNKNOWN',source_year_observation_single_observer=True,P0=a['P0'],article_start_contents='303',article_end_or_completeness_verified=False)
with (R/'data/metadata/E784_exposure_log.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
paths=[p.relative_to(R).as_posix() for base in ['data/raw/external_methods/E784','literature/notes/E784'] for p in (R/base).rglob('*') if p.is_file()]
note='E784 CLOSED:302literalnormaldelivery→200exact24,674,631bytePDF/md5/sha1/SHA256;twoengines516pagesvsmetadata520UNKNOWN/degradedwarning retained. FixedPDF1–10once/144dpi:PDF7printsHermesACHTERBAND1874(conflictscatalogue1886);PDF10contentsRosearsnotaria303. Articlebody/encoderunread.20entity/26redirect/13geometrycontrols;62bindingadditiveauditPASS. P0PARTIAL earlyauditbeforerendercomplete/failurepreserved;unchangedcheckerpassebeforeviews, noretryGET/rerender.0native/protectedbody; nextregisterarticlelocation/reading.'
print(seal('E784','reports/E784_HERMES_SCAN_ADMISSION_IDENTITY_REPORT.md',note,paths,'Exact derivative PDF and ten fixed identity pages; original execution ordering partial',b))
