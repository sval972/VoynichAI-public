from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_142.json')['closed_scopes']==226
e=read('data/metadata/E926_exposure_log.json');url='https://link.springer.com/article/10.1007/s10032-017-0293-7'
assert e['GT_definition_creation_uncertainty_and_study_TRAIN_not_established']and e['study_setup_section5_forward_reference_visible']and e['forward_reference_managed_link_id']==37 and e['managed_source_ref']=='turn104view0'
# Consume only the already human-read16kwindow, never the retained rawreturn/tail.
wa=read('results/E926/v1/window_audit.json');w=wa['projection']['window'];assert len(w)==16000 and hashlib.sha256(w.encode('utf8')).hexdigest()==e['window_SHA256']
lines=[line for line in w.splitlines()if line.startswith('L79:')];assert len(lines)==1
line=lines[0];token='\ue200cite\ue20237\u20205\ue201'
assert token in line and 'We describe the design of the different experiments'in line and 'Section'in line
assert '\ue200cite\ue202turn104view0\ue201'in w
position=w.index(token,w.index('L79:'));history='data/metadata/E927_named_section_history.json'
h=drive('data/metadata/OP006_source_history_index.json',dict(url=url,sha256=None,PDF_pages=[]),history)
hits=[];exact=[]
for base in ['reports','literature/notes']:
 for p in(R/base).glob('*.md'):
  t=p.read_text(encoding='utf8').casefold()
  if 'link.springer.com'in t or 's10032-017-0293-7'in t or 'heterogeneous computing and parameter tuning'in t:hits.append(p.relative_to(R).as_posix())
  if 's10032-017-0293-7'in t or 'heterogeneous computing and parameter tuning'in t:exact.append(p.relative_to(R).as_posix())
reviewed=['reports/LR072_SUPPORT_TABLE_PRIOR_ART_REPORT.md','reports/LR104_DCS_RECONSTRUCTION_SEMANTICS_REPORT.md','reports/E925_PUBLISHER_POINTER_MISMATCH_REPORT.md','reports/E926_CITING_WORK_GT_NEGATIVE_REPORT.md']
write('data/metadata/E927_named_section_preparation.json',dict(utc=now(),registered=False,executed=False,source_work_URL=url,known_raw_target_SHA256=None,PDF_pages=[],observed_selected_title=read('data/metadata/E926_selected_work_preparation.json')['observed_selected_title'],
 source_exposure='data/metadata/E926_exposure_log.json',source_exposure_SHA256=sha('data/metadata/E926_exposure_log.json'),source_final='results/E926/v1/independent_audit.json',source_final_SHA256=sha('results/E926/v1/independent_audit.json'),source_seal_SHA256=sha('results/E926/report_artifact_manifest.json'),
 named_section_forward_reference=dict(managed_source_ref='turn104view0',link_id=37,visible_label='5',context='Study experimental design as explicitly described in already read window',source_line='L79',token_span=dict(start=position,end=position+len(token)),line_UTF8_SHA256=hashlib.sha256(line.encode('utf8')).hexdigest(),actual_target_href_unknown=True),
 proposed_tool_args=dict(click=[dict(ref_id='turn104view0',id=37)],response_length='long'),proposed_window_scalar_cap=16000,history_path=history,history_SHA256=sha(history),history_status=h['status'],manual_domain_or_work_report_candidates=hits,manual_exactwork_candidates=exact,reviewed_completed_reports=reviewed,unreviewed_candidates_require_read_before_registration=sorted(set(hits+exact)-set(reviewed)),
 prior_identity_exposures_and_closed_scopes='Samework E925search8k/7223tailclosed/titleDIFFERStarget; E926oneopen16k/identityexplicit/GT-TRAINbothFalse/18639tailclosed/namedSection5forwardreference. PriorotherworksLR072/LR104closed/exclusions. E923exact2011HEADclosed/noGET/body; E9246364/E9208294tails/E921omittedlinksclosed.',
 unresolved_before_registration=['namednumericSection5_and_fulltitle_readiness','fixedrepresentation_and_primaryGT_secondaryrole_rules','sourcekind_error_missingsection_outcomes','completepath_namedsection_and_partialprocess_qualification'],
 same_work_additional_exposure_not_independent_or_pristine=True,newview_may_overlap_old_machineprocessed_source=True,no_old_rawreturn_tail_or_projection_rerender=True,only_prior_already_read_window_used_for_pointer_basis=True,no_click_open_search_PDF_asset_dataset_label_pixel_native_or_model=True,miss_not_firstuse_pristine_independence=True))
print('E927 explicitnamedSection5 forwardreference/history/draft only; oldretainedtail unread/no click.')
