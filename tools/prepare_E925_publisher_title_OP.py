from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_140.json')['closed_scopes']==224
e=read('data/metadata/E924_exposure_log.json');title='DIBCO 2009: document image binarization contest'
assert e['observed_bibliographic_title']==title and e['qualified_literal_count']==0 and e['selected_URL']is None and e['unread_remainder_scalars']==6364
assert e['title_spans_in_already_read_window']==[dict(start=135,end=182),dict(start=7561,end=7608)]
root='https://link.springer.com/';history='data/metadata/E925_proposed_publisher_root_history.json'
h=drive('data/metadata/OP006_source_history_index.json',dict(url=root,sha256=None,PDF_pages=[]),history)
hits=[];titlehits=[]
for base in ['reports','literature/notes']:
 for p in(R/base).glob('*.md'):
  t=p.read_text(encoding='utf8').casefold()
  if 'link.springer.com'in t:hits.append(p.relative_to(R).as_posix())
  if title.casefold()in t:titlehits.append(p.relative_to(R).as_posix())
reviewed=['reports/LR072_SUPPORT_TABLE_PRIOR_ART_REPORT.md','reports/LR104_DCS_RECONSTRUCTION_SEMANTICS_REPORT.md','reports/E924_2009_LOCATOR_NEGATIVE_REPORT.md']
write('data/metadata/E925_publisher_title_preparation.json',dict(utc=now(),registered=False,executed=False,proposed_root=root,root_status='PROPOSED_PUBLISHER_NAMESPACE_NOT_AUTHENTICATED_FOR_TARGET',observed_title=title,
 title_source_exposure='data/metadata/E924_exposure_log.json',title_source_exposure_SHA256=sha('data/metadata/E924_exposure_log.json'),title_spans=e['title_spans_in_already_read_window'],
 proposed_tool_args=dict(search_query=[dict(q='"'+title+'"',domains=['link.springer.com'])],response_length='short'),history_path=history,history_SHA256=sha(history),history_status=h['status'],
 manual_domain_report_candidates=hits,manual_exacttitle_report_candidates=titlehits,reviewed_completed_reports=reviewed,unreviewed_candidates_require_read_before_registration=sorted(set(hits+titlehits)-set(reviewed)),
 source_final='results/E924/v1/independent_audit.json',source_final_SHA256=sha('results/E924/v1/independent_audit.json'),source_seal_SHA256=sha('results/E924/report_artifact_manifest.json'),basis_report_hashes={p:sha(p)for p in reviewed},
 prior_domain_work_exposures='LR072otherconstraintworks/closedroutes; LR104otherSanskritwork/reconstruction/protectedexamplesquarantined; E924sameobservedtitle/querywindowonly/notpaperidentity/noqualifyingURL. E9232011HEADclosed/noGET/body/unknowncause.',
 proposed_next_question='PublisherarticleURI literal only; fulltitle-bibliography/GT semantics deferred to separatehistory/frozenreading',no_DOI_author_year_volume_version_inferred=True,
 old_E920_tail8294_and_E924_tail6364_and_E921_omitted_links_not_read=True,no_search_request_page_asset_dataset_label_pixel_native_or_model=True,miss_not_firstuse_pristine_independence=True))
print('E925 exactobservedtitle/proposedpublisher history/draft only; no search or source body.')
