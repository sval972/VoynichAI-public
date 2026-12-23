from pathlib import Path
from urllib.parse import urlencode
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_143.json')['closed_scopes']==227
e=read('data/metadata/E924_exposure_log.json');title='DIBCO 2009: document image binarization contest';assert e['observed_bibliographic_title']==title
params=[('query.title',title),('rows','5'),('select','DOI,title,author,issued,type,URL')];url='https://api.crossref.org/works?'+urlencode(params)
history='data/metadata/E928_original_title_query_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url=url,sha256=None,PDF_pages=[]),history)
hits=[];titlehits=[]
for base in ['reports','literature/notes']:
 for p in(R/base).glob('*.md'):
  t=p.read_text(encoding='utf8').casefold()
  if 'api.crossref.org'in t:hits.append(p.relative_to(R).as_posix())
  if title.casefold()in t:titlehits.append(p.relative_to(R).as_posix())
reviewed=['reports/E140_IMAGE_SYNTHESIS_REPORT.md','reports/E896_RECENT_CATALOGUE_METADATA_REPORT.md','reports/E896_OPERATIONAL_STAGING_AND_SEARCH_ADDENDUM.md','reports/E924_2009_LOCATOR_NEGATIVE_REPORT.md','reports/E925_PUBLISHER_POINTER_MISMATCH_REPORT.md','reports/E926_CITING_WORK_GT_NEGATIVE_REPORT.md','reports/E927_NAMED_SECTION_UNASSESSABLE_REPORT.md']
write('data/metadata/E928_original_title_preparation.json',dict(utc=now(),registered=False,executed=False,URL=url,parameters=params,observed_title=title,known_target_SHA256=None,PDF_pages=[],original_title_basis='data/metadata/E924_exposure_log.json',original_title_basis_SHA256=sha('data/metadata/E924_exposure_log.json'),
 previous_final='results/E927/v1/independent_audit.json',previous_final_SHA256=sha('results/E927/v1/independent_audit.json'),previous_seal_SHA256=sha('results/E927/report_artifact_manifest.json'),history_path=history,history_SHA256=sha(history),history_status=h['status'],
 manual_API_domain_candidates=hits,manual_exacttitle_candidates=titlehits,reviewed_completed_reports=reviewed,unreviewed_candidates_require_read_before_registration=sorted(set(hits+titlehits)-set(reviewed)),
 basis_report_hashes={p:sha(p)for p in reviewed},prior_API_query_conventions='tools/prepare_E896_query_OP.py',prior_API_query_conventions_SHA256=sha('tools/prepare_E896_query_OP.py'),
 prior_exposures_and_closed_scopes='E140OtsuAPI/closedmethodscope; E896differentrecentVoynichquery/20metadatarecords/knownoverlaps+laterpartialLR152DEVELOPMENT/excluded/no rawrerender. E924originaltitlecontext; E925differentcitingpointer; E926GT-TRAINFalse; E927main5notready/null/closedoneclick/no lineshift-copyrepair. Oldretainedtailsclosed.',
 proposed_question='Original observedtitle exact-normalizedmetadata match and singleunambiguousDOIliteral, not methods or GT proof',proposed_entity_byte_cap=512*1024,proposed_max_items=5,
 unresolved_before_registration=['requestmetadata_status_MIME_length_encoding_deadline_gates','strictboundedJSON_and_fieldprojection_schema','prospective_title_normalization_DOIliteral_firstrow_ambiguity_gates','fullpositive_negative_refusal_partialprocess_and_outputqualification'],
 no_DOI_author_year_or_edition_inferred_from_memory=True,no_GET_query_record_article_PDF_abstract_dataset_label_pixel_native_or_model=True,miss_not_firstuse_pristine_independence=True))
print('E928originalobservedtitle/Crossrefexactquery history+draft only; no GET or metadataresponse.')
