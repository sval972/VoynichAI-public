from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E1074_partial_preservation import check
assert check();url='https://www.blissymbolics.org/';out='data/metadata/E1083_proposed_provider_history.json'
subprocess.run([sys.executable,'-B','-X','utf8',str(R/'tools/lookup_source_history.py'),'--url',url,'--output',out],cwd=R,check=True)
review=['reports/E1082_SEGAR_FIRST_PAIR_FIXED_UNITS_REPORT.md','reports/E1081_SEGAR_FIXED_PAIR_ACQUISITION_REPORT.md','reports/E708_RESEARCH_DECISION_NOTE.md','reports/E834_WILLIS_READINESS_AUDIT_REPORT_v2.md','reports/E954_REAL_CHARACTER_LAUNCH_PARTIAL_REPORT.md','experiments/E954_REAL_CHARACTER_SOURCE_LOCATOR_PROTOCOL.md','reports/E1076_CHARACTERIE_DOCUMENTATION_LOCATOR_REPORT.md','reports/RESEARCH_DECISION_AFTER_E1082.md']
write('data/metadata/E1083_prior_source_review.json',dict(utc=now(),proposed_provider_namespace=url,provider_and_named_document_identity='UNVERIFIED_PROPOSAL',history_SHA256=sha(out),completed_review_bindings={p:sha(p)for p in review},bounded_registry_and_report_filename_name_scan='NO_BLISSYMBOLICS_ENTRY_FOUND_NOT_PROOF_OF_ABSENCE',prior_exposure_not_certified_pristine=True,no_E954_or_Bright_or_Segar_view_rescue=True,no_E1074_or_E1053_replay=True,no_source_requests_or_views=True))
print('E1083 proposed provider exact namespace history/manual closed-scope review saved; identity unverified, zero source requests.')
