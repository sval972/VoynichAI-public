from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
r=read('data/metadata/E943_preregistration.json');a=read('results/E943/v1/independent_audit.json');assert read('logs/resume_20261019_checkpoint_160.json')['closed_scopes']==244
out='data/metadata/E945_exact_PDF_page1_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url=r['URL'],sha256=r['source_SHA256'],PDF_pages=[1]),out);roles=[]
for version in a['metadata']['extractor_outlines']:
 role=version['role'];heads=version['headings'];first=[x for x in heads if x['PDF_page']==1 and x['Roman']=='I'and x['derived_title']=='introduction'];following=[x for x in heads if x['PDF_page']==1 and x['Roman']=='II'and x['derived_title']=='methodsandparticipants'];assert len(first)==len(following)==1
 source='results/E943/v1/run/'+role+'/text/p1.txt';assert sha(source)==a['bindings'][source];count=[x['text_scalars']for x in version['page_counts']if x['PDF_page']==1];assert len(count)==1
 roles.append(dict(role=role,source_path=source,source_SHA256=sha(source),source_page_text_scalars=count[0],start_after_heading=first[0]['end'],end_before_next_heading=following[0]['start'],selected_section_scalars=following[0]['start']-first[0]['end'],next_section_boundary=dict(PDF_page=1,Roman='II',start=following[0]['start']),prior_fullpage_machine_processed_and_DEVELOPMENT_quarantined=True))
assert [x['selected_section_scalars']for x in roles]==[1733,1752]
reports=['reports/E944_EVALUATION_SECTION_READINESS_NEGATIVE_REPORT.md','reports/E943_RETAINED_PDF_SECTION_OUTLINE_REPORT.md','reports/E942_POSTCLOSURE_LINT_EXPOSURE_ADDENDUM.md','reports/E942_FIRST_PAGE_TEXT_COVERAGE_REPORT.md','reports/E941_FULL_CITATION_LOCATOR_NEGATIVE_REPORT.md']
write('data/metadata/E945_intro_history_preparation.json',dict(utc=now(),registered=False,executed=False,PDF_source_path=r['source_path'],PDF_source_SHA256=r['source_SHA256'],URL=r['URL'],physical_PDF_pages=[1],history_path=out,history_SHA256=sha(out),history_status=h['status'],history_document_candidates=[x['path']for x in h['document_hits']],role_sources=roles,reviewed_reports={x:sha(x)for x in reports},question='Introductory benchmark setup: explicit reference definition, creation, uncertainty and same-release TRAIN; exclude participant methods',prior_E941_search_exposed_intro_and_E942_lint_extra_page1_exposure=True,page1_whole_DEVELOPMENT_quarantined_not_pristine_or_independent=True,E942_full_original_lint_return_NOT_RETAINED_unshown_middle_UNKNOWN=True,E944_negative_unchanged_and_sectionIII_closed=True,no_sourcebody_network_PDFparse_or_render=True,index_miss_not_firstuse_pristine_or_independence=True))
print('E945 exact page1 history and known I-to-II boundaries recorded; prior development exposure explicit, no body read.')
