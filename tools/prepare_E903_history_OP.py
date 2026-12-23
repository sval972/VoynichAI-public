"""Metadata discovery prerequisite; no search, page or image request."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.lookup_source_history import drive
from tools.E896_common import write,sha,now
root='https://library.si.edu/'
h=drive('data/metadata/OP006_source_history_index.json',dict(url=root,sha256=None,PDF_pages=[]),
        'data/metadata/E903_source_history.json')
call=dict(search_query=[dict(q='"Plants of the coast of Coromandel" Roxburgh',domains=['library.si.edu'])],response_length='short')
write('data/metadata/E903_tool_plan.json',dict(utc=now(),calls=[call],max_search_queries=1,
    max_opens_clicks_finds_images=0,window_scalars=8000,serialized_return_cap=2**21,
    institutional_root=root,unverified_bibliographic_hypothesis='Roxburgh / Plants of the coast of Coromandel'))
prior=['reports/E895_RETAINED_CONTROL_SCHEMA_COMPLETION_REPORT.md',
 'reports/E900_ANONYMOUS_REORDERED_IMAGE_FEATURE_REPORT.md','reports/E901_RECORDED_METADATA_TECHNICAL_STOP_REPORT.md',
 'reports/E902_DISTINCT_PRINTED_BOTANICAL_CATALOGUE_REPORT.md',
 'reports/LR159_BOTANICAL_PLATE_CATALOGUE_SEED_REPORT.md','reports/E856_KNOWN_SOURCE_CONTROL_DESIGN_REPORT.md']
write('data/metadata/E903_history_review.json',dict(utc=now(),lookup_status=h['status'],
    literal_root_lookup_before_registration=True,exact_new_result_URLs_not_known_and_not_opened=True,
    manual_review='Filename-only completed Markdown report/protocol search for library.si.edu/Smithsonian/Roxburgh/Coromandel found only the new draft; bounded review cannot prove first use or independence.',
    prior_report_bindings={p:sha(p)for p in prior},
    closed_scopes='E902 exact Woodville query; all Curtis/Morgan/Egerton/Greek/Willis/etc old windows unchanged',
    no_first_use_pristine_or_independent_botanical_witness_claim=True,
    new_scope_reason='A distinct work/institution hypothesis for later cross-book illustration-control readiness, not E902 alternate-client rescue'))
print('E903 exact one-search plan and bounded history prerequisite retained, no source accessed.')
