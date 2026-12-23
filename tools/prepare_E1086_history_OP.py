from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E1074_partial_preservation import check
assert check();assert read('data/metadata/E1085_process_outcome.json')['primary']is True
url='https://www.blissymbolics.org/images/bliss-rules.pdf';digest='7a743b374d53d5f6ef072cfd4e04af0a877c6ad94f8c62f334030e594760ce7c'
subprocess.run([sys.executable,'-B','-X','utf8',str(R/'tools/lookup_source_history.py'),'--url',url,'--sha256',digest,'--pages','1','--output','data/metadata/E1086_source_history.json'],cwd=R,check=True)
review=['reports/E1085_ROOT_REFERENCE_PDF_CONTAINER_REPORT.md','experiments/E1085_ROOT_REFERENCE_PDF_CONTAINER_PROTOCOL.md','reports/E1084_EXACT_RULES_INDEX_HREF_REPORT.md','reports/E1083_BLISSYMBOLICS_RULE_DOCUMENT_LOCATOR_REPORT.md','reports/E1074_ORIGINAL_SOURCE_DELIVERY_PARTIAL_REPORT.md','experiments/E1074_ORIGINAL_DELIVERY_STOP_ADDENDUM.md']
write('data/metadata/E1086_prior_source_review.json',dict(utc=now(),history_SHA256=sha('data/metadata/E1086_source_history.json'),completed_manual_review_bindings={p:sha(p)for p in review},known_prior_source_GETs=1,known_prior_container_readers=2,known_prior_document_text_or_pixel_views=0,previous_query_and_index_titles_exposed=True,first_use_or_pristine_or_independence_claim=False,page_1_proposed_only=True,prior_E1083_False_and_E1084_INDEX_ONLY_preserved=True,no_E1074_or_E1053_source_replay=True))
print('E1086 exact URL/SHA/page1 history retained; bounded index not independence proof; no document extraction or view.')
