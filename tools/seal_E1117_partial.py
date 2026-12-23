"""Close new source access, retain original partial and separate forensic audit."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def main():
    out=ROOT/'results/E1117/manifest.json';assert not out.exists()
    for p,h in load('results/E1117/producer_partial_freeze.json')['bindings'].items():assert sha(p)==h,p
    audit=load('results/E1117/forensic_audit.json');assert audit['forensic_audit_passed'] and audit['original_scientific_primary'] is None
    assert not (ROOT/'results/E1117/v1/summary.json').exists() and not (ROOT/'results/E1117/v1/complete.json').exists()
    prep=load('data/metadata/unseen_base_transport_preparation.json')
    closure=dict(utc=datetime.now(timezone.utc).isoformat(),experiment='E1117',status='CLOSED_TO_FURTHER_ACCESS_ORIGINAL_PARTIAL_RETAINED',
        groups=prep['groups'],pages=prep['pages'],roles_unchanged_validation=True,
        producer_E1111_derived_passes_per_configuration=1,auditor_E1111_derived_passes_per_configuration=0,
        unused_original_auditor_passes_retired=True,remaining_derived_source_passes=0,
        original_source_body_passes=0,original_E1111_body_budget_unchanged_zero=True,
        scientific_primary=None,no_new_feature_design_from_VAL=True,protected_N1_observation_not_a_design_feature=True,
        no_auto_rerun_or_backfill=True,new_producer_partial_separate_from_original31=True)
    p=ROOT/'data/metadata/E1117_exposure_log.json';assert not p.exists();p.write_text(json.dumps(closure,indent=2)+'\n',encoding='utf-8')
    paths=[p for d in ('results/E1117','logs/E1117') for p in (ROOT/d).rglob('*') if p.is_file()]
    paths += [ROOT/p for p in ('data/metadata/unseen_base_transport_human_approval.json','data/metadata/E1117_preregistration.json',
        'data/metadata/E1117_exposure_log.json','data/metadata/E1117_forensic_audit_freeze.json',
        'experiments/PROPOSED_UNSEEN_BASE_VAL_TRANSPORT.md','experiments/E1117_PRODUCER_PARTIAL_AUDIT_ADDENDUM.md',
        'reports/E1117_UNSEEN_BASE_TRANSPORT_PARTIAL_REPORT.md','tools/audit_E1117_producer_partial.py','tools/seal_E1117_partial.py',
        'tests/test_E1117_zero_density_failure.py')]
    out.write_text(json.dumps(dict(original_producer_partial=True,scientific_primary=None,forensic_audit_passed=True,
        source_access_closed=True,original_summary_absent=True,
        bindings={p.relative_to(ROOT).as_posix():sha(p.relative_to(ROOT)) for p in sorted(set(paths))}),indent=2)+'\n',encoding='utf-8')
    print('E1117 original partial sealed; primaryNone; all further source access closed')
if __name__=='__main__':main()
