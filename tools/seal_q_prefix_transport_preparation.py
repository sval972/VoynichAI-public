"""Seal bounded readiness; does not authorize or execute protected evaluation."""
import hashlib,json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def load(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8'))

def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()

def main():
    output=ROOT/'logs/q_prefix_transport_preparation/manifest.json'
    assert not output.exists()
    prep=load('data/metadata/q_prefix_transport_preparation.json')
    frozen=load('data/metadata/q_prefix_transport_code_freeze.json')
    assert frozen['source_free_tests']==27 and not frozen['protected_body_opened']
    assert frozen['preparation_sha256']==sha('data/metadata/q_prefix_transport_preparation.json')
    for bindings in (prep['bindings'],frozen['bindings']):
        for path,digest in bindings.items():
            assert sha(path)==digest,path
    for path in ('results/E1111','data/metadata/E1111_preregistration.json','data/metadata/q_prefix_transport_human_approval.json'):
        assert not (ROOT/path).exists(),path
    for filename in ('expected_producer_refusal.txt','expected_auditor_refusal.txt'):
        assert 'PermissionError:' in (ROOT/'logs/q_prefix_transport_preparation'/filename).read_text(encoding='utf-8')
    paths=[ROOT/p for p in frozen['bindings']]
    paths += [ROOT/'data/metadata/q_prefix_transport_preparation.json',ROOT/'data/metadata/q_prefix_transport_code_freeze.json',
              ROOT/'experiments/PROPOSED_Q_PREFIX_VAL_TRANSPORT.md',ROOT/'reports/Q_PREFIX_TRANSPORT_READINESS.md',
              ROOT/'tools/prepare_q_prefix_transport.py',ROOT/'tools/seal_q_prefix_transport_preparation.py']
    paths += [p for p in (ROOT/'logs/q_prefix_transport_preparation').rglob('*') if p.is_file()]
    output.write_text(json.dumps(dict(status='AWAITING_EXPLICIT_PROTECTED_SCOPE_AUTHORIZATION',
        scientific_outcome_absent=True,protected_result_paths_absent=True,
        tests=27,expected_refusals=2,opaque_hash_checks_not_source_body_parsing=True,
        bindings={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(paths))}),indent=2)+'\n',encoding='utf-8')
    print('Transport readiness sealed; no authorization or E1111result created')

if __name__=='__main__':
    main()
