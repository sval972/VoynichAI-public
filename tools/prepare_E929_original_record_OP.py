from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_144.json')['closed_scopes']==228
a=read('results/E928/v1/independent_audit.json');m=a['metadata'];row=m['records'][m['selected_index']]
assert a['prediction_pass']is True and m['matching_indices']==[0]and row['DOI']=='10.1007/s10032-010-0115-7'
url=row['public_static_URL'];assert url=='https://doi.org/10.1007/s10032-010-0115-7'
history='data/metadata/E929_original_DOI_URL_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url=url,sha256=None,PDF_pages=[]),history)
hits=[];aliases=[];title=row['raw_titles'][0];doi=row['DOI']
for base in ['reports','literature/notes']:
 for p in(R/base).glob('*.md'):
  t=p.read_text(encoding='utf8').casefold()
  if url.casefold()in t or doi.casefold()in t or title.casefold()in t:hits.append(p.relative_to(R).as_posix())
  if 's10032-010-0115-7'in t:aliases.append(p.relative_to(R).as_posix())
reviewed=['reports/E924_2009_LOCATOR_NEGATIVE_REPORT.md','reports/E925_PUBLISHER_POINTER_MISMATCH_REPORT.md','reports/E926_CITING_WORK_GT_NEGATIVE_REPORT.md','reports/E927_NAMED_SECTION_UNASSESSABLE_REPORT.md','reports/E928_ORIGINAL_TITLE_DOI_METADATA_REPORT.md']
write('data/metadata/E929_original_record_preparation.json',dict(utc=now(),registered=False,executed=False,URL=url,DOI_literal=doi,expected_observed_title=title,known_raw_target_SHA256=None,PDF_pages=[],selected_metadata_row=0,selected_metadata_type=row['type'],selected_metadata_derived_authors=row['authors_first4'],selected_metadata_issued_date_parts=row['issued_date_parts'],
 source_final='results/E928/v1/independent_audit.json',source_final_SHA256=sha('results/E928/v1/independent_audit.json'),source_seal_SHA256=sha('results/E928/report_artifact_manifest.json'),source_exposure='data/metadata/E928_exposure_log.json',source_exposure_SHA256=sha('data/metadata/E928_exposure_log.json'),source_API_entity_SHA256=a['bindings']['data/raw/catalogue/E928/entity.bin'],API_entity_SHA_not_targetpage_checksum=True,
 proposed_tool_args=dict(open=[dict(ref_id=url)],response_length='long'),proposed_window_scalar_cap=16000,history_path=history,history_SHA256=sha(history),history_status=h['status'],manual_exactURI_DOI_or_title_candidates=hits,manual_knownDOI_token_alias_candidates=aliases,reviewed_completed_reports=reviewed,unreviewed_candidates_require_read_before_registration=sorted(set(hits+aliases)-set(reviewed)),
 date_role_uncertainty='Catalogueissued[[2010,5,13]], priorsecondarycitingreference2011, title2009; differentfields/relationshipUNRESOLVED/no online-print or edition inference.',
 prior_exposures_and_closed_scopes='E924observedtitle; E925differentcitingworkselected; E926citingworkGT-TRAINFalse/18639tailclosed; E927samecitingworknamedsectionnull/18587tailclosed/no alternativeclick-lineoffset-windowextension/ancillaryfailedrecorderpreserved. E928selectedjournalmetadataonly/similarconference+otherroundsunselected/notmerged. Oldtails/omittedlinksclosed.',
 unresolved_before_registration=['identity_sourcekind_and_fixedwindow_contract','primary_referenceannotation_definition_vs_task_output','secondaryrole_scopes_and_explicit_date_role_fields','fullfinal_knownanswer_and_partialprocess_qualification'],
 no_managedopen_DOIresolution_search_page_PDF_asset_dataset_label_pixel_native_or_model=True,no_DOI_author_year_or_edition_filled_from_memory=True,miss_not_firstuse_pristine_independence=True))
print('E929exactoriginalmetadataDOIURL history/draft only; date-rolesunresolved/no source open.')
