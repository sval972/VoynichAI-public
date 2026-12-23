from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_141.json')['closed_scopes']==225
e=read('data/metadata/E925_exposure_log.json');url='https://link.springer.com/article/10.1007/s10032-017-0293-7'
assert e['selected_URL']==url and e['selected_record_title_differs_from_target']and e['selected_excerpt_cites_target_not_target_identity']and e['unread_remainder_scalars']==7223
history='data/metadata/E926_selected_literal_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url=url,sha256=None,PDF_pages=[]),history)
hits=[];exact=[]
for base in ['reports','literature/notes']:
 for p in(R/base).glob('*.md'):
  t=p.read_text(encoding='utf8').casefold()
  if 'link.springer.com'in t or 's10032-017-0293-7'in t or 'heterogeneous computing and parameter tuning'in t:hits.append(p.relative_to(R).as_posix())
  if url in t or 's10032-017-0293-7'in t or 'heterogeneous computing and parameter tuning'in t:exact.append(p.relative_to(R).as_posix())
reviewed=['reports/LR072_SUPPORT_TABLE_PRIOR_ART_REPORT.md','reports/LR104_DCS_RECONSTRUCTION_SEMANTICS_REPORT.md','reports/E925_PUBLISHER_POINTER_MISMATCH_REPORT.md']
write('data/metadata/E926_selected_work_preparation.json',dict(utc=now(),registered=False,executed=False,URL=url,known_target_SHA256=None,PDF_pages=[],observed_selected_title=e['selected_result_observed_title'],original_query_target_title=e['original_query_target_title'],title_mismatch_explicit_not_originaltargetidentity=True,
 source_exposure='data/metadata/E925_exposure_log.json',source_exposure_SHA256=sha('data/metadata/E925_exposure_log.json'),source_final='results/E925/v1/independent_audit.json',source_final_SHA256=sha('results/E925/v1/independent_audit.json'),source_seal_SHA256=sha('results/E925/report_artifact_manifest.json'),
 proposed_tool_args=dict(open=[dict(ref_id=url)],response_length='long'),proposed_window_scalar_cap=16000,history_path=history,history_SHA256=sha(history),history_status=h['status'],manual_domain_or_work_report_candidates=hits,manual_exact_literal_or_title_candidates=exact,reviewed_completed_reports=reviewed,unreviewed_candidates_require_read_before_registration=sorted(set(hits+exact)-set(reviewed)),
 prior_identity_exposures_and_closed_scopes='E925firstselectedcitingpapersearchcontext/8kexposed/notopened/titleDIFFERStarget/7223tailclosed/secondsurveyunselected; E924title/2009pathFalse/6364tailclosed; E9208294tail/E921omittedlinksclosed. LR072/LR104differentpublisherworks/closedroutes/exposures preserved. E923exact2011HEADclosed/noGET/body/unknowncause.',
 unresolved_before_registration=['identity_and_erroronly_source_readiness_predicate','claimschema_scopes_resourcecontexts_GTdefinition_vs_algorithmoutput','primaryGT_and_secondaryrole_gates_notproviderTRAINadmission','fullfinal_knownanswer_and_partialprocess_checks'],
 proposed_question='Selectedcitingworkidentity plus explicit studyGTannotation meaning, creation, uncertainty and scopedroles; not originaltargetidentity or physicaltruth',search_wrapper_SHA_not_target_page_checksum=True,miss_not_firstuse_pristine_independence=True,no_open_search_page_PDF_asset_dataset_label_pixel_native_or_model=True))
print('E926exactselectedcitingwork history/draft only, identity/GTgates unresolved prospectively; no bodyopen.')
