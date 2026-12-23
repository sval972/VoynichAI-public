from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_152.json')['closed_scopes']==236
URL='https://vc.ee.duth.gr/h-dibco2016/';history='data/metadata/E937_literal_release_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url=URL,sha256=None,PDF_pages=[]),history)
prior=read('data/metadata/E920_exposure_log.json');assert URL in prior['unselected_qualified_URLs']and prior['remainder_not_read']
hits=[]
for folder in ['reports','experiments','literature/notes']:
 for p in(R/folder).glob('*.md'):
  if URL.casefold()in p.read_text('utf8').casefold():hits.append(p.relative_to(R).as_posix())
reports=['reports/E920_BINARIZATION_LOCATOR_REPORT.md','reports/E921_LABEL_MEANING_ROLE_REPORT.md','reports/E922_LOCAL_NAMED_TOOL_POINTER_REPORT.md','reports/E923_METADATA_FIRST_UNAVAILABLE_REPORT.md','reports/E928_ORIGINAL_TITLE_DOI_METADATA_REPORT.md','reports/E929_ORIGINAL_RECORD_UNAVAILABLE_REPORT.md','reports/E912_JOINING_UNCERTAINTY_REPORT.md','reports/E930_CONTINUITY_JOIN_CREATION_REPORT.md','reports/E936_KNOWN_TRAIN_COARSE_LAYOUT_REPORT.md','reports/E037_CONDITIONAL_LAYOUT_REPORT.md']
write('data/metadata/E937_release_metadata_preparation.json',dict(utc=now(),registered=False,executed=False,URL=URL,known_raw_source_SHA256=None,proposed_PDF_pages=[],history_path=history,history_SHA256=sha(history),history_status=h['status'],manual_literal_URL_candidates=hits,prior_exposure='E920alreadyreadfirst8000scalarsearchwindow/unselected2016locator+description; no known2016pagebodyread from this record',prior_exposure_SHA256=sha('data/metadata/E920_exposure_log.json'),old_closed_2019_result_not_substituted=True,old_2011_route_and_2010_DOI_not_retried=True,distinct_named_release_not_independent_document_or_dataset_proof=True,only_literal2016_HTMLmetadata_proposed=True,no_dataset_image_GT_or_external_holdout_value_admission=True,E936_native_view_closed_H006_untested=True,reason_not_repeat_paragraph_flag_audit='E002/E037alreadydocument markerabsenceunknown andstrictZLparagraphsupportFAIL; newrealmeasurementreferenceabstraction remains a stronger unresolved prerequisite',reviewed_reports={p:sha(p)for p in reports},unreviewed_document_candidates=sorted(set([x['path']for x in h['document_hits']]+hits)-set(reports)-{'experiments/E921_LABEL_MEANING_ROLE_PROTOCOL.md'}),E920_unread8294tail_CLOSED=True,miss_not_firstuse_pristine_or_independence=True,no_network_or_source_body_or_pixel_access=True))
print('E937 distinctliteral2016 metadata proposal/history only; prior exposure and closed scopes retained.')
