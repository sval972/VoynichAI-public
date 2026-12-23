from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_139.json')['closed_scopes']==223
root='https://vc.ee.duth.gr/';history='data/metadata/E924_proposed_methods_root_history.json'
h=drive('data/metadata/OP006_source_history_index.json',dict(url=root,sha256=None,PDF_pages=[]),history)
hits=[];yearhits=[]
for base in ['reports','literature/notes']:
 for p in(R/base).glob('*.md'):
  t=p.read_text(encoding='utf8').casefold()
  if 'vc.ee.duth.gr'in t or 'dibco'in t:hits.append(p.relative_to(R).as_posix())
  if any(x in t for x in ['dibco2009','dibco 2009','dibco-2009','dibco_2009']):yearhits.append(p.relative_to(R).as_posix())
reviewed=['reports/E920_BINARIZATION_LOCATOR_REPORT.md','reports/E921_LABEL_MEANING_ROLE_REPORT.md','reports/E922_LOCAL_NAMED_TOOL_POINTER_REPORT.md','reports/E923_METADATA_FIRST_UNAVAILABLE_REPORT.md']
pending=sorted(set(hits+yearhits)-set(reviewed))
write('data/metadata/E924_methods_query_preparation.json',dict(utc=now(),registered=False,executed=False,proposed_root=root,root_status='PROPOSED_NAMESPACE_PREVIOUSLY_USED_NOT_PROVIDER_AUTHENTICATION',
 proposed_tool_args=dict(search_query=[dict(q='site:vc.ee.duth.gr "DIBCO 2009" "ground truth" "evaluation"',domains=['vc.ee.duth.gr'])],response_length='short'),
 proposed_target_year_work_status='PROSPECTIVE_UNVERIFIED_DISTINCT_2009_METHODS_HYPOTHESIS_NOT_EXACT_PAPER_IDENTITY',history_path=history,history_SHA256=sha(history),history_status=h['status'],
 manual_domain_or_work_report_candidates=hits,manual_2009_report_candidates=yearhits,reviewed_completed_reports=reviewed,unreviewed_candidates_require_read_before_registration=pending,
 source_final='results/E923/v1/independent_audit.json',source_final_SHA256=sha('results/E923/v1/independent_audit.json'),source_seal_SHA256=sha('results/E923/report_artifact_manifest.json'),
 basis_report_hashes={p:sha(p)for p in reviewed+['reports/E912_JOINING_UNCERTAINTY_REPORT.md','reports/E398_INSTITUTIONAL_MINIM_ILLUSTRATION_REPORT.md','reports/E401_CATMUS_METADATA_ROLES_REPORT.md']},
 prior_identity_exposure_and_closed_scopes='E920onequery/8kread/8294remainderclosed; E921selected2019HTML and allmachineattributes/exposed3770text/23humanlinksomitted/noGT-TRAINproof; E922named2011pointer; E923oneHEAD/noGET/body/refusalopaque/closednochangeorcopyrepair.',
 possible_prior_2009_pointer_or_closed_remainder_overlap_unknown=True,do_not_read_old_anchorlist_or_closed_remainder_to_certify_novelty=True,
 no_search_request_page_asset_dataset_label_pixel_native_or_model=True,miss_not_firstuse_pristine_independence=True))
print('E924 distinct proposed2009methods query history/draft only; no search/body access.')
