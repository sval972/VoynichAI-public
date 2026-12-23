from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E902_seed import QUERY,FIELDS,URL,CAP
from tools.lookup_source_history import drive
from tools.E896_common import write,sha,now
assert not (R/'data/metadata/E902_preregistration.json').exists()
h=drive('data/metadata/OP006_source_history_index.json',dict(url=URL,sha256=None,PDF_pages=[]),
        'data/metadata/E902_source_history.json')
prior=['reports/LR159_BOTANICAL_PLATE_CATALOGUE_SEED_REPORT.md',
 'reports/E856_KNOWN_SOURCE_CONTROL_DESIGN_REPORT.md','reports/E895_RETAINED_CONTROL_SCHEMA_COMPLETION_REPORT.md',
 'reports/E900_ANONYMOUS_REORDERED_IMAGE_FEATURE_REPORT.md','reports/E901_RECORDED_METADATA_TECHNICAL_STOP_REPORT.md',
 'reports/E780_HERMES_CATALOGUE_METADATA_REPORT.md','reports/E781_HERMES_ENDPOINT_HYPOTHESIS_REPORT.md',
 'reports/E787_MENTZ_ARCHIVE_LOCATOR_REPORT.md','reports/E788_MENTZ_GIVEN_NAME_SERIAL_REPORT.md',
 'reports/E798_BANDINI_DIGITIZER_METADATA_REPORT.md','reports/E803_WILLIS_DIRECT_CATALOGUE_REPORT.md']
write('data/metadata/E902_query_seed.json',dict(utc=now(),QUERY=QUERY,FIELDS=FIELDS,URL=URL,entity_cap=CAP,
    sort='identifier asc',rows=10,page=1,source_hypothesis='Woodville / Medical botany; unverified catalogue lead',
    no_network_or_book_access_in_seed=True))
write('data/metadata/E902_history_review.json',dict(utc=now(),lookup_status=h['status'],
    prior_report_bindings={p:sha(p)for p in prior},manual_review='Bounded completed-report review and filename-only title/name search; no Woodville botanical prior found in those Markdown records. Not exhaustive raw-record review.',
    prior_API_use='InternetArchive advancedsearch used by E781/E787/E788/E798/E803/LR159; interface reuse is not source independence',
    closed_scopes='All old Curtis/Hermes/Mentz/Bandini/Willis queries and book windows remain closed',
    new_scope_difference='One distinct literal Woodville/Medical botany query, no old-source rescue',
    first_use_or_pristine_independence_not_established=True,
    botanical_truth_copying_edition_and_model_pretraining_overlap_unknown=True))
print('E902 exact query/history prerequisite retained; no network or raw-source read.')
