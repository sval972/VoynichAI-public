from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text());sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
a=read('results/E814/v1/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['P2']=='CONTAINER_CONSISTENCY_ONLY' and a['checked_bindings']==772 and a['page_count']==105 and a['network_starts']==2
for p,h in a['bindings'].items():assert sha(p)==h,p
assert read('data/metadata/E814_preregistration.json')['utc']<read('data/metadata/E814_code_freeze.json')['utc']<read('results/E814/v1/admission/start.json')['utc']
g=read('logs/storage_resume_2026_10_03/OP_E814_final_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
paths=[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E814').glob('*') if p.is_file()]+['logs/storage_resume_2026_10_03/OP_E814_final_v1'+x for x in ['.log','_guard.json']]
x=dict(ordinary_GET_attempts=2,HTTP_statuses=[302,200],PDF_bytes=67216752,raw_source=dict(path=a['source_path'],sha256=a['source_sha256']),page_count=105,metadata_imagecount=105,printed_identity='UNVERIFIED_CATALOGUE_CANDIDATE_ONLY',page_views=0,text_or_geometry_or_render_or_OCR_reads=0,native_or_holdout_exposures=0,all_owned_children_ended=True,source_scope_closed=True,external_review=False,strict_wire_validation_claimed=False)
with (R/'data/metadata/E814_exposure_log.json').open('x') as f:json.dump(x,f,indent=2);f.write('\n')
note='E814 CLOSED:fixed catalogue1602 PDF, two ordinaryGETs302empty/200(67216752bytes), independentlycheckedliteralArchive deliveryredirect. Metadata MD5SHA1match/ownSHA256650f47ec6d81942beb35be55ea5a534ff7872601453a11d2d58843b450f4aced, strictpypdf/pdfinfo105unencryptedpages equalsmetadataimagecountonly. Printedidentity/rules/copies2/collationUNVERIFIED; zero views/text/geometry/OCR/native/holdout.61controls/16syntheticstagedfunctiondrivers/3realprocesscases/179runtimefiles/772-bindingseparateauditPASS.80MiBcapfixedfromknownsizebeforedata;oversizebufferonly/notfullcapstream. Prospectivev2encoding/resourceprosecorrectionbeforeimplementation preserved, preflight8correct/nofailedE814v1.18.3441136sec/sixownedchildrenended/guardsclean. Separateearlier-edition evidence scope/notE813measurementrescue; nextfixedidentityread afterfreshhashlookup.'
print(seal('E814','reports/E814_WILLIS_1602_PDF_ADMISSION_REPORT.md',note,paths,'Complete catalogue-matched PDF bytes and two-tool container count only; no page or printed identity read',a['bindings']))
