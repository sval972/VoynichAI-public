from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text());sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
a=read('results/E805/v1/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['P2']=='CONTAINER_CONSISTENCY_ONLY' and a['checked_bindings']==789 and a['page_count']==49 and a['network_starts']==2
for p,h in a['bindings'].items():assert sha(p)==h,p
assert read('data/metadata/E805_preregistration.json')['utc']<read('data/metadata/E805_code_freeze.json')['utc']<read('results/E805/v1/admission/start.json')['utc']
g=read('logs/storage_resume_2026_10_03/OP_E805_final_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
paths=[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E805').glob('*') if p.is_file()]+['logs/storage_resume_2026_10_03/OP_E805_final_audit_v1'+x for x in ['.log','_guard.json']]
x=dict(ordinary_GET_attempts=2,HTTP_statuses=[302,200],PDF_bytes=34202185,raw_source=dict(path=a['source_path'],sha256=a['source_sha256']),page_count=49,metadata_imagecount=49,printed_identity='UNVERIFIED_CATALOGUE_CANDIDATE_ONLY',page_views=0,text_or_geometry_or_render_or_OCR_reads=0,native_or_holdout_exposures=0,all_owned_children_ended=True,source_scope_closed=True,external_review=False,strict_wire_validation_claimed=False)
with (R/'data/metadata/E805_exposure_log.json').open('x') as f:json.dump(x,f,indent=2);f.write('\n')
note='E805 CLOSED:two ordinaryGETs302(empty)/200(34202185bytes), one independently checked literal Archive delivery redirect. Exact advertised size/MD5/SHA1; ownSHA256a11b4ac9…; strictpypdf/pdfinfo49unencryptedpages equals metadata imagecount only. Printedidentity/rules/examples UNVERIFIED; zero views/text/geometry/OCR/native/holdout reads.59controls/16 synthetic stageddrivers/3 real owned-process cases/789-binding separate audit PASS. Initial wrong one-page control expectation preserved; v2preflight8pages passed before source/freezecommit620a31537.10.0917743sec/six owned childrenended/guardsclean. Next separately register fixed identity/example reading after newhash history lookup.'
print(seal('E805','reports/E805_WILLIS_1638_PDF_ADMISSION_REPORT.md',note,paths,'Complete catalogue-matched PDF bytes and two-tool container count only; no page or printed identity read',a['bindings']))
