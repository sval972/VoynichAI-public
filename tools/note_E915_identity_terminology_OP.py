from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now,local
report='reports/E915_NAMED_WEBSITE_ANCHOR_REPORT.md';seal='results/E915/report_artifact_manifest.json'
assert read(seal)['hashes'][report]==sha(report)
assert 'TwoHIGHidentitytext blocks' in local(report).read_text(encoding='utf8')
write('data/metadata/E915_identity_terminology_addendum.json',dict(utc=now(),original_report=report,original_report_SHA256=sha(report),
 original_seal=seal,original_seal_SHA256=sha(seal),original_wording='TwoHIGHidentitytext blocks',
 precise_interpretation='Two complete source-text identity blocks satisfy the registered literal predicate.',
 no_HIGH_confidence_grade_in_original_observation_schema=True,no_calibrated_confidence_or_independent_authentication_claim=True,
 plain_language='The source text matched the rule; no separate confidence score was measured for those blocks.',
 original_report_and_immutable_seal_unchanged=True,additive_note_outside_original_seal_bound_at_checkpoint=True,
 no_source_reread_reparse_new_analysis_or_result_change=True))
print('E915identity adjective clarified additively; original report/seal/data/results unchanged.')
