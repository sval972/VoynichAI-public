from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from tools.lookup_source_history import drive
from tools.E896_common import write,sha,now
from tools.E905_seed import QUERY,FIELDS,URL,CAP
h=drive('data/metadata/OP006_source_history_index.json',dict(url=URL,sha256=None,PDF_pages=[]),
    'data/metadata/E905_source_history.json')
prior=['reports/LR159_BOTANICAL_PLATE_CATALOGUE_SEED_REPORT.md',
    'reports/E902_DISTINCT_PRINTED_BOTANICAL_CATALOGUE_REPORT.md',
    'reports/E903_INSTITUTIONAL_ILLUSTRATION_SOURCE_DISCOVERY_REPORT.md',
    'reports/E904_WITHDRAWN_CLASS_REJECTION_REPORT.md',
    'reports/E856_KNOWN_SOURCE_CONTROL_DESIGN_REPORT.md','reports/E781_HERMES_ENDPOINT_HYPOTHESIS_REPORT.md']
write('data/metadata/E905_query_seed.json',dict(utc=now(),QUERY=QUERY,FIELDS=FIELDS,URL=URL,
    entity_cap=CAP,rows=10,page=1,sort='identifier asc',
    bibliographic_hypothesis='Millspaugh / American medicinal plants, unverified',
    planned_execution_permission='Reviewed tool-level require_escalated public metadata request, exact URL/caps only',
    no_network_or_book_access_in_preparation=True))
write('data/metadata/E905_history_review.json',dict(utc=now(),lookup_status=h['status'],
    manual_review='Bounded filename-only Markdown search for Millspaugh/American medicinal plants found no match before this draft; this does not prove first use or independence.',
    prior_report_bindings={p:sha(p) for p in prior},
    prior_API_use='LR159/E781 and other scopes; API reuse is not source independence',
    closed_scopes='E902Woodville/E903Roxburgh/Curtis and all old source/query windows remain unchanged',
    reason='E904 rejection counterexample requires separately grounded source/label controls before a prospective different rejection procedure',
    no_source_edition_label_truth_copying_or_pretraining_independence_claim=True,
    no_old_network_failure_cause_inferred_or_retry_authorized=True))
print('E905 exact new-work query and bounded history prerequisite retained; no source contacted.')
