from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E1074_partial_preservation import check
assert check();assert read('data/metadata/E1083_process_outcome.json')['primary']is False and read('results/E1083/v1/reading/return.json')['status']=='COMPLETE'
url='https://www.blissymbolics.org/index.php/other-resources';out='data/metadata/E1084_exact_index_source_history.json'
subprocess.run([sys.executable,'-B','-X','utf8',str(R/'tools/lookup_source_history.py'),'--url',url,'--output',out],cwd=R,check=True)
review=['reports/E1083_BLISSYMBOLICS_RULE_DOCUMENT_LOCATOR_REPORT.md','experiments/E1083_BLISSYMBOLICS_RULE_DOCUMENT_LOCATOR_PROTOCOL.md','reports/RESEARCH_DECISION_AFTER_E1083.md','reports/E1078_SEGAR_CATALOGUE_TEXT_RELATION_REPORT.md','reports/E1082_SEGAR_FIRST_PAIR_FIXED_UNITS_REPORT.md','reports/E708_RESEARCH_DECISION_NOTE.md']
write('data/metadata/E1084_prior_source_review.json',dict(utc=now(),url=url,source_role='KNOWN_FIRST_INDEX_ONLY_NOT_RULES_DOCUMENT',outcome_informed_exploratory=True,literal_entry_from_complete_E1083_view='The Fundamental rules Blissymbolics',history_SHA256=sha(out),completed_review_bindings={p:sha(p)for p in review},E1083_primary_remains=False,E1083_source_followups_remain=0,no_changed_query_or_domain_or_copy=True,no_private_source_or_unshown_pointer_mining=True,prior_known_index_managed_page_reads=0,known_search_excerpt_exposure=True,no_first_use_pristine_or_independence_claim=True))
print('E1084 exact known first resource-index history saved for distinct exploratory link metadata question; E1083False unchanged, no source call.')
