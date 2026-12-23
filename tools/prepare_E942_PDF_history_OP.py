from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
hints=read('data/metadata/E941_observed_bibliographic_hints.json');url=hints['pdf_literal'];assert url=='https://users.iit.demokritos.gr/~bgat/ICFHR_2016_DIBCO.pdf'
path='data/metadata/E942_literal_PDF_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url=url,sha256=None,PDF_pages=[1]),path)
matches=[]
for folder,pattern in [('reports','*.md'),('literature/notes','*.md'),('data/metadata','*.json')]:
 for p in (R/folder).glob(pattern):
  if p.stat().st_size>2097152 or p.name.startswith('OP006_'):continue
  t=p.read_text('utf8').casefold()
  if any(x in t for x in ['icfhr_2016_dibco.pdf','10.1109/icfhr.2016.0118']):matches.append(p.relative_to(R).as_posix())
reviewed=['reports/E914_INSTITUTIONAL_POINTER_REPORT.md','reports/E916_LOCAL_METHODS_POINTER_REPORT.md','reports/E917_PUBLISHER_RECORD_PARTIAL_REPORT.md','reports/E919_ANNOTATION_METHODS_UNAVAILABLE_REPORT.md','reports/E937_DISTINCT_2016_METADATA_UNAVAILABLE_REPORT.md','reports/E938_2016_RELATED_LOCATOR_NEGATIVE_REPORT.md','reports/E939_CATALOGUE_KEY_UNAVAILABLE_REPORT.md','reports/E940_DBLP_METADATA_UNASSESSED_REPORT.md','reports/E941_FULL_CITATION_LOCATOR_NEGATIVE_REPORT.md']
write('data/metadata/E942_PDF_history_preparation.json',dict(utc=now(),registered=False,executed=False,URL=url,proposed_physical_PDF_pages=[1],proposed_question='FIRST_PAGE_TEXT_TITLE_AUTHOR_LITERAL_COVERAGE_ONLY; no pixels or inkGT admission',history_path=path,history_SHA256=sha(path),history_status=h['status'],index_document_candidates=[x['path']for x in h['document_hits']],manual_literal_metadata_report_candidates=matches,reviewed_related_reports={x:sha(x)for x in reviewed},prior_source_E941_search_exposed_abstract_intro_not_rawPDF=True,old_E919_different_paper_route_closed=True,known_closedIEEE8270154_no_recovery=True,no_known_current_PDF_SHA256=True,index_miss_not_firstuse_pristine_or_independence=True,no_network_or_PDF_body_read=True))
print('E942 literal PDF/page1 history only. Candidates:',matches)
