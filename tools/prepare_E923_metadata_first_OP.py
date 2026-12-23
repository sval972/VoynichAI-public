from pathlib import Path
import sys,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_138.json')['closed_scopes']==222
a=read('results/E922/v1/independent_audit.json');assert a['P1']=='NAMED_EVALUATION_TOOL_POINTER_ONLY'and a['prediction_pass']is True
url=a['analysis']['selected_named_pointer']['resolved_URL'];assert url=='http://utopia.duth.gr/~ipratika/DIBCO2011/benchmark'
history='data/metadata/E923_resource_literal_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url=url,sha256=None,PDF_pages=[]),history)
hits=[]
for base in ['reports','literature/notes']:
 for p in(R/base).glob('*.md'):
  text=p.read_text(encoding='utf8').casefold()
  if url.casefold()in text or 'utopia.duth.gr'in text or re.search(r'dibco[\s_-]*2011',text):hits.append(p.relative_to(R).as_posix())
known={'reports/E920_BINARIZATION_LOCATOR_REPORT.md','reports/E921_LABEL_MEANING_ROLE_REPORT.md','reports/E922_LOCAL_NAMED_TOOL_POINTER_REPORT.md'}
write('data/metadata/E923_metadata_first_preparation.json',dict(utc=now(),registered=False,executed=False,URL=url,known_target_SHA256=None,proposed_PDF_pages=[],
 source_final='results/E922/v1/independent_audit.json',source_final_SHA256=sha('results/E922/v1/independent_audit.json'),source_seal_SHA256=sha('results/E922/report_artifact_manifest.json'),
 history_path=history,history_SHA256=sha(history),history_status=h['status'],manual_domain_work_or_literal_candidates=hits,
 unreviewed_other_candidate_reports_require_read_before_registration=[p for p in hits if p not in known],
 prior_review='E922onecompleteanchor18/staticHTTPpointer, no fetch; E921noGT-definition/TRAINproof/23linkdisplayomitted; E920tailclosed. Same institution/work names not independence or actual type.',
 proposed_plan='ONEHEAD exactHTTPURL, no redirect/retry/scheme/client change; conditional ONEGET SAMEURL onlyifsuccessful unambiguous eligible text/html metadata at HEAD and GET, fixedcaps/encoding/prefix question before source.',
 unresolved_before_registration=['preciseHEADheaderschema/status/type/length/charset/ambiguitygate','GETpre-bodyeligibility/encoding/size/timecaps','boundedHTMLdefinition-role question and independent full-path checks'],
 no_HEAD_GET_page_asset_dataset_label_pixel_native_or_model=True,headerclaims_not_actual_format_identity_checksum_GT_or_TRAIN=True,
 HTTP_literal_not_TLSauthenticated_or_automatically_upgraded=True,misses_not_firstuse_pristine_independence=True))
print('E923exactHTTP literal history/metadata-first draft only; no HEAD or GET.')
