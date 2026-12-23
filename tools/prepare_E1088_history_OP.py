from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E1086_partial_preservation import check
assert check();assert read('data/metadata/E1087_process_outcome.json')['primary']is True
url='https://www.blissymbolics.org/images/bliss-rules.pdf';h='7a743b374d53d5f6ef072cfd4e04af0a877c6ad94f8c62f334030e594760ce7c';out='data/metadata/E1088_source_history.json'
subprocess.run([sys.executable,'-B','-X','utf8',str(R/'tools/lookup_source_history.py'),'--url',url,'--sha256',h,'--pages','2','--output',out],cwd=R,check=True)
paths=['reports/E1085_ROOT_REFERENCE_PDF_CONTAINER_REPORT.md','reports/E1086_ORIGINAL_PRE_EXTRACTION_RUNTIME_PARTIAL_REPORT.md','experiments/E1086_ORIGINAL_RUNTIME_STOP_ADDENDUM.md','reports/E1087_ACTUAL_INTERPRETER_GATE_QUALIFICATION_REPORT.md','reports/E1084_EXACT_RULES_INDEX_HREF_REPORT.md','reports/E1083_BLISSYMBOLICS_RULE_DOCUMENT_LOCATOR_REPORT.md']
write('data/metadata/E1088_prior_source_review.json',dict(utc=now(),history_SHA256=sha(out),completed_manual_review_bindings={p:sha(p)for p in paths},known_prior_GETs=1,known_prior_container_engines=2,known_prior_actual_text_APIs=0,known_prior_source_text_or_pixel_views=0,prior_search_index_labels_primed=True,E1086_firstpage_identity_question_closed_no_retry=True,distinct_question='Physical page2 navigation entries about graphic units or composition only; no document identity/author/edition recovery',unmatched_history_not_first_use_or_pristine_or_independence=True,all_original_missing_paths_preserved=True))
print('E1088 exact URL/SHA/proposed physicalpage2 history and completed-scope review retained; no source text or pixels.')
