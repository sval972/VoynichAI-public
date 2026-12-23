"""Literal selected-item history and planning metadata only; no new request."""
from pathlib import Path
import sys
import re
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
a=read('results/E905/v1/independent_audit.json')
assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['P1']=='CATALOGUE_METADATA_ONLY' and a['prediction_pass']is True
m=a['metadata']
identifier=m['selected_identifier']
assert re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,99}',identifier)
row=[r for r in m['records']if r['reason']=='SELECTED']
assert len(row)==1 and row[0]['identifier']==identifier
url='https://archive.org/metadata/'+identifier
h=drive('data/metadata/OP006_source_history_index.json',dict(url=url,sha256=None,PDF_pages=[]),
    'data/metadata/E906_source_history.json')
write('data/metadata/E906_selected_item_preparation.json',dict(utc=now(),
    experiment_registered=False,experiment_executed=False,identifier=identifier,URL=url,
    origin_final='results/E905/v1/independent_audit.json',origin_final_SHA256=sha('results/E905/v1/independent_audit.json'),
    origin_seal='results/E905/report_artifact_manifest.json',origin_seal_SHA256=sha('results/E905/report_artifact_manifest.json'),
    selected_bibliographic_fields={k:row[0]['metadata'][k]for k in ['title','creator','year','date','volume']},
    history_status=h['status'],history_SHA256=sha('data/metadata/E906_source_history.json'),
    manual_review='Bounded literal-ID Markdown search finds the new E905 report/ROADMAP; no earlier identified-item report in that search. Not exhaustive raw-record review or first-use proof.',
    prior_API_and_uncertainty_report='reports/LR160_SELECTED_BOTANICAL_ITEM_METADATA_REPORT.md',
    prior_API_and_uncertainty_report_SHA256=sha('reports/LR160_SELECTED_BOTANICAL_ITEM_METADATA_REPORT.md'),
    prior_exposure='E905 bibliographic query/derived catalogue metadata only; no selected item response, files, book, PDF, OCR or images',
    closed_scope='E905 query closed; no alternate catalogue ID, volume inference from sibling copies or old-source retry',
    first_use_independence_pristine_rights_file_access_and_label_truth_unknown=True,
    selected_volume_remains_unknown=row[0]['metadata']['volume']is None,
    no_filename_guessed_or_file_request_started=True,
    E905_pipeline_tool_launch=dict(requested_sandbox_permissions='require_escalated',
        tool_returned_exit_code=0,guard_path='logs/storage_resume_2026_10_03/OP_E905_pipeline_v1_guard.json',
        guard_SHA256=sha('logs/storage_resume_2026_10_03/OP_E905_pipeline_v1_guard.json'),
        caller_observation_not_OS_privilege_attestation_or_old_failure_diagnosis=True)))
print('E906 exact selected-item URL/history prepared; volume remains UNKNOWN; no new network/file access.')
