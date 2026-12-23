from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_153.json')['closed_scopes']==237
root='https://ieeexplore.ieee.org/';history='data/metadata/E938_proposed_namespace_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url=root,sha256=None,PDF_pages=[]),history)
hits=[]
for folder in ['reports','literature/notes']:
 for p in(R/folder).glob('*.md'):
  text=p.read_text('utf8').casefold()
  if 'ieeexplore.ieee.org'in text or 'h-dibco2016'in text or 'h-dibco 2016'in text:hits.append(p.relative_to(R).as_posix())
reviewed=['reports/E916_LOCAL_METHODS_POINTER_REPORT.md','reports/E917_PUBLISHER_RECORD_PARTIAL_REPORT.md','reports/E920_BINARIZATION_LOCATOR_REPORT.md','reports/E921_LABEL_MEANING_ROLE_REPORT.md','reports/E923_METADATA_FIRST_UNAVAILABLE_REPORT.md','reports/E928_ORIGINAL_TITLE_DOI_METADATA_REPORT.md','reports/E929_ORIGINAL_RECORD_UNAVAILABLE_REPORT.md','reports/E937_DISTINCT_2016_METADATA_UNAVAILABLE_REPORT.md']
write('data/metadata/E938_paper_locator_preparation.json',dict(utc=now(),registered=False,executed=False,proposed_namespace=root,namespace_not_authenticated_by_query=True,exact_call=dict(search_query=[dict(q='site:ieeexplore.ieee.org "H-DIBCO 2016" competition paper',domains=['ieeexplore.ieee.org'])],response_length='short'),history_path=history,history_SHA256=sha(history),history_status=h['status'],manual_report_candidates=hits,reviewed_reports={p:sha(p)for p in reviewed},unreviewed_candidates=sorted(set(hits+[x['path']for x in h['document_hits']])-set(reviewed)),known_closed_document_IDs=['8270154'],known_closed_literal='https://ieeexplore.ieee.org/abstract/document/8270154',E917_original_final_ABSENT_and_bibliography_UNKNOWN=True,no_E917_body_or_bibliography_recovery=True,E937_exact2016_HTMLroute_stays_CLOSED=True,no_2019_substitution_or_2011_2010_route_repair=True,original2016_paper_title_DOI_identity_unestablished=True,query_locator_only_not_source_definition_or_dataset_admission=True,index_miss_not_firstuse_pristine_or_independence=True,no_network_or_source_body_or_pixel_request=True))
print('E938 one new2016-related bibliographic locator proposal/history only; knownclosedIEEEID excluded prospectively.')
