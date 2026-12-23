from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_146.json')['closed_scopes']==230
root='https://catalogue.bnf.fr/';history='data/metadata/E931_proposed_catalogue_root_history.json'
h=drive('data/metadata/OP006_source_history_index.json',dict(url=root,sha256=None,PDF_pages=[]),history)
domain=[];work=[];own='reports/RESEARCH_DECISION_AFTER_E930.md'
for base in ['reports','literature/notes']:
 for p in(R/base).glob('*.md'):
  name=p.relative_to(R).as_posix()
  if name==own:continue
  t=p.read_text(encoding='utf8').casefold()
  if 'catalogue.bnf.fr'in t:domain.append(name)
  if 'alberti'in t or 'cifris'in t:work.append(name)
reviewed=['reports/E708_RESEARCH_DECISION_NOTE.md','reports/E912_JOINING_UNCERTAINTY_REPORT.md','reports/E926_CITING_WORK_GT_NEGATIVE_REPORT.md','reports/E929_ORIGINAL_RECORD_UNAVAILABLE_REPORT.md','reports/E930_CONTINUITY_JOIN_CREATION_REPORT.md','reports/E398_INSTITUTIONAL_MINIM_ILLUSTRATION_REPORT.md','reports/E507_HORIZONTAL_RUN_SOURCE_CONTAMINATION_REPORT.md','reports/E400_CATMUS_BYTES_FOOTER_REPORT.md','reports/E401_CATMUS_METADATA_ROLES_REPORT.md','reports/LR032_HISTORICAL_ABBREVIATION_REFERENCE_ACCESS_REPORT.md','reports/LR115_MEDIEVAL_SHORTHAND_RULE_READINESS_REPORT.md','reports/E788_MENTZ_GIVEN_NAME_SERIAL_REPORT.md','reports/E815_WILLIS_1602_FIXED_READINESS_REPORT.md','reports/LR033_HISTORICAL_ILLUSTRATED_CIPHER_SOURCE_REPORT.md','reports/LR034_HISTORICAL_KEY_ALIGNMENT_READINESS_REPORT.md']
write('data/metadata/E931_catalogue_preparation.json',dict(utc=now(),registered=False,executed=False,proposed_root=root,namespace_not_provider_authentication=True,proposed_lookup_keys=['Alberti','De cifris'],lookup_keys_not_source_verified_title_author_date_or_edition=True,proposed_tool_args=dict(search_query=[dict(q='"Alberti" "De cifris"',domains=['catalogue.bnf.fr'])],response_length='short'),history_path=history,history_SHA256=sha(history),history_status=h['status'],manual_domain_report_candidates=domain,manual_work_report_candidates=work,reviewed_completed_reports=reviewed,unreviewed_candidates_require_read_before_registration=sorted(set(domain+work+[x['path']for x in h['document_hits']])-set(reviewed)),basis_report_hashes={p:sha(p)for p in reviewed+[own]},new_decision_note_not_a_prior_external_witness=own,old_exposure_overlap_unknown_no_tail_peek=True,no_search_page_body_asset_native_model_access=True,miss_not_firstuse_pristine_or_independence=True,previous_physical_track_NOT_READY=True,new_H002_documentary_question_not_old_source_copy_or_edition_repair=True))
print('E931 prospective catalogue namespace/work history and bounded decision recorded; no query or source access.')
