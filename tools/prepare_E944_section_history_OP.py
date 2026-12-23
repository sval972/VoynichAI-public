from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
r=read('data/metadata/E943_preregistration.json');a=read('results/E943/v1/independent_audit.json');assert a['metadata']['selected_key']==dict(PDF_page=3,Roman='III',derived_title='evaluationmeasures')
path='data/metadata/E944_exact_PDF_page3_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url=r['URL'],sha256=r['source_SHA256'],PDF_pages=[3]),path);roles=[]
for v in a['metadata']['extractor_outlines']:
 role=v['role'];rows=v['headings'];start=[x for x in rows if x['PDF_page']==3 and x['Roman']=='III'and x['derived_title']=='evaluationmeasures'];end=[x for x in rows if x['PDF_page']==4 and x['Roman']=='IV'];assert len(start)==len(end)==1 and end[0]['start']==0
 source='results/E943/v1/run/'+role+'/text/p3.txt';assert sha(source)==a['bindings'][source];size=[x['text_scalars']for x in v['page_counts']if x['PDF_page']==3];assert len(size)==1
 roles.append(dict(role=role,source_path=source,source_SHA256=sha(source),source_page_text_scalars=size[0],start_after_heading=start[0]['end'],end_at_page3_EOF=size[0],selected_section_scalars=size[0]-start[0]['end'],next_section_boundary=dict(PDF_page=4,Roman='IV',start=0),prior_fullpage_machine_processed_not_human_body_read=True))
reports=['reports/E943_RETAINED_PDF_SECTION_OUTLINE_REPORT.md','reports/E942_POSTCLOSURE_LINT_EXPOSURE_ADDENDUM.md','reports/E942_FIRST_PAGE_TEXT_COVERAGE_REPORT.md','reports/E937_DISTINCT_2016_METADATA_UNAVAILABLE_REPORT.md']
write('data/metadata/E944_section_history_preparation.json',dict(utc=now(),registered=False,executed=False,PDF_source_path=r['source_path'],PDF_source_SHA256=r['source_SHA256'],URL=r['URL'],physical_PDF_pages=[3],history_path=path,history_SHA256=sha(path),history_status=h['status'],history_document_candidates=[x['path']for x in h['document_hits']],role_specific_versions_and_frozen_proposed_bounds=roles,reviewed_reports={p:sha(p)for p in reports},question='Explicit reference-ink meaning, creation, uncertainty and same-release TRAIN support in selected evaluation section ONLY',no_new_PDF_parse_network_render_or_body_read=True,prior_E943_allpages_text_machine_processed_and_headingread=True,E942_page1_DEVELOPMENT_quarantine_and_lostlintreturn_unknown_preserved=True,index_miss_not_firstuse_pristine_or_independence=True))
print('E944 page3 literal/sourcehistory and exact alreadyregistered section boundaries prepared; no body read.')
