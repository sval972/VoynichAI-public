"""Seal reviewable preapproval result, including its independent dependencies."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    out=ROOT/'results/unseen_base_transport_preparation/manifest.json';assert not out.exists()
    ready=json.loads((ROOT/'results/unseen_base_transport_preparation/readiness.json').read_text());assert ready['protected_record_reads']==0
    assert not (ROOT/'data/metadata/unseen_base_transport_human_approval.json').exists()
    assert not (ROOT/'results/E1117').exists()
    paths=[p for d in ('results/unseen_base_transport_preparation','logs/unseen_base_transport_preparation') for p in (ROOT/d).rglob('*') if p.is_file()]
    for d in ('tools','data/metadata'):
        paths += [p for p in (ROOT/d).glob('*unseen_base*transport*') if p.is_file()]
    paths += [ROOT/p for p in ('src/statistics/unseen_val_transport.py','tests/test_unseen_val_transport.py',
        'experiments/PROPOSED_UNSEEN_BASE_VAL_TRANSPORT.md','reports/UNSEEN_BASE_TRANSPORT_READINESS.md','tools/audit_E1116.py')]
    out.write_text(json.dumps(dict(status='READY_PENDING_EXACT_HUMAN_APPROVAL',protected_record_reads=0,
        original_E1111_body_scope_closed=True,source_free_tests=21,
        bindings={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(paths))}),indent=2)+'\n',encoding='utf-8')
    print('Preapproval unseen-base transport packet sealed; no protected evaluation authorized')
if __name__=='__main__':main()
