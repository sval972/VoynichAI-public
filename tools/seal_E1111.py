"""Close and seal the approved one-shot transport evaluation."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]

def load(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8'))

def main():
    out=ROOT/'results/E1111/manifest.json';assert not out.exists()
    audit=load('results/E1111/v1/audit.json');summary=load('results/E1111/v1/summary.json')
    report=(ROOT/'reports/E1111_Q_PREFIX_VAL_TRANSPORT_REPORT.md').read_text(encoding='utf-8')
    assert audit['passed'] and summary['outcome']=='CONDITIONAL_TRANSPORT_SUPPORTED'
    for s in summary['configurations']:
        for v in (s['expected']['decimal'],s['excess']['decimal'],s['log2_likelihood_ratio_or2']):
            assert f'{v:.6f}' in report
    approval=load('data/metadata/q_prefix_transport_human_approval.json')
    exposure=dict(utc=datetime.now(timezone.utc).isoformat(),experiment='E1111',status='CLOSED_BUDGET_CONSUMED',
        groups=approval['groups'],pages=approval['pages'],previously_E128_evaluated_not_pristine=True,
        unknown_public_exposure_unresolved=True,roles_unchanged_validation=True,
        producer_body_passes_per_witness=1,auditor_body_passes_per_witness=1,remaining_body_passes=0,
        f57_prefix_metadata_only_no_body_features=True,final_provider_test_otherVAL_closed=True,
        no_new_feature_design_from_this_VAL=True,scope_cannot_auto_rerun=True)
    exposurepath=ROOT/'data/metadata/E1111_exposure_log.json';assert not exposurepath.exists()
    exposurepath.write_text(json.dumps(exposure,indent=2)+'\n',encoding='utf-8')
    paths=[p for p in (ROOT/'results/E1111/v1').rglob('*') if p.is_file()]
    paths += [p for p in (ROOT/'logs/E1111').glob('*') if p.is_file()]
    paths += [ROOT/p for p in ('data/metadata/E1111_preregistration.json','data/metadata/E1111_exposure_log.json',
        'data/metadata/q_prefix_transport_human_approval.json','data/metadata/q_prefix_transport_preparation.json',
        'data/metadata/q_prefix_transport_code_freeze.json','experiments/PROPOSED_Q_PREFIX_VAL_TRANSPORT.md',
        'reports/E1111_Q_PREFIX_VAL_TRANSPORT_REPORT.md','tools/run_q_prefix_val_transport.py',
        'tools/audit_q_prefix_val_transport.py','tools/record_q_prefix_transport_approval.py','tools/seal_E1111.py')]
    out.write_text(json.dumps(dict(audit_passed=True,report_table_checked=True,protected_scope_closed=True,
        bindings={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(paths))}),indent=2)+'\n',encoding='utf-8')
    print('E1111 sealed; authorized transport supported; source-body budget consumed/closed')

if __name__=='__main__':
    main()
