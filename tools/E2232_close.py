"""Close completed E2232 using output records and byte-integrity checks only."""
from pathlib import Path
import gzip
import hashlib
import json

R = Path(__file__).resolve().parents[1]
OUT = R / 'results/E2232/recovery1'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(name, value):
    with (R / name).open('x', encoding='utf8') as f:
        json.dump(value, f, indent=2, sort_keys=True)
        f.write('\n')


def main():
    registration = read(R / 'data/metadata/E2232_registration.json')
    recovery = read(R / 'data/metadata/E2232_recovery1_registration.json')
    partials = read(R / 'data/metadata/E2232_interrupted_producer_manifest.json')
    receipts = {p: read(OUT / (p + '_complete.json')) for p in ('producer', 'auditor')}
    counts = {}
    for phase, receipt in receipts.items():
        assert receipt['freeze_commit'] == recovery['freeze_commit']
        assert receipt['status'] == ('COMPLETE' if phase == 'producer' else 'AUDIT_PASS')
        for path, digest in receipt['outputs'].items():
            assert sha(R / path) == digest, path
        journal = [json.loads(x) for x in (OUT / (phase + '_source_journal.jsonl')).read_text().splitlines()]
        assert len(journal) == 2
        counts[phase] = len(journal)
    for path, digest in {**registration['bindings'], **recovery['bindings'], **partials['files'], **registration['sources']}.items():
        assert sha(R / path) == digest, path
    original_journal = (R / 'results/E2232/producer_source_journal.jsonl').read_text().splitlines()
    assert len(original_journal) == 2
    verification = read(OUT / 'independent_verification.json')
    parity = read(OUT / 'partial_replay_parity.json')
    assert verification['status'] == parity['status'] == 'PASS'
    data = json.loads(gzip.decompress((OUT / 'producer.json.gz').read_bytes()))
    summary = {'outcome': data['outcome'], 'views': {v: x['assessment'] for v, x in data['views'].items()}}
    summary['physical_group_union'] = len({f['group'] for x in data['views'].values() for f in x['frames']})
    summary['related_view_group_entries'] = sum(len(x['book']) for x in data['views'].values())
    write('data/metadata/E2232_numeric_summary.json', summary)
    write('data/metadata/E2232_binding_and_source_check.json', {
        'status': 'PASS', 'original_bindings': len(registration['bindings']),
        'recovery_bindings': len(recovery['bindings']), 'original_partials_preserved': len(partials['files']),
        'source_checksums_verified_without_JSON_decoding': True, 'source_body_admissions': 0,
        'output_checksums_verified': True, 'source_journals': {**counts, 'original_interrupted_producer': 2},
        'freeze_commit': recovery['freeze_commit']})
    write('data/metadata/E2232_exposure_log.json', {
        'id': 'E2232', 'status': 'CLOSED', 'sources': registration['sources'],
        'new_role': registration['source_role'], 'whole_parent_JSON_decoded_during_workers': True,
        'projection': 'E2231 frames and original cohorts; E2228 original model definitions; old return fits unused',
        'passes_per_file': {'interrupted_producer': 1, 'authorized_recovery_producer': 1, 'auditor': 1},
        'total_source_file_admissions': 6, 'producer_technical_recoveries_consumed': 1,
        'unused_auditor_and_output_recoveries': 'RETIRED',
        'protected_raw_images_external_and_old_ancestor_bodies': 0,
        'pristine_confirmation': False, 'original_scopes_preserved': True})
    write('data/metadata/E2232_closure.json', {
        'id': 'E2232', 'status': 'CLOSED', 'outcome': data['outcome'],
        'freeze_commit': recovery['freeze_commit'], 'bindings': len(registration['bindings']),
        'producer': receipts['producer'], 'auditor': receipts['auditor'], 'independent_verification': verification,
        'source_file_admissions': 6, 'interrupted_producer_original_files': len(partials['files']),
        'partial_replay_parity': 'PASS; duplicate evidence, not a replication',
        'producer_technical_recoveries_consumed': 1, 'unused_recoveries': 'RETIRED',
        'original_output_root_remains_incomplete': True, 'successful_output_root': 'results/E2232/recovery1',
        'native_rehearsal_verifier_entrypoints_closed': True,
        'automatic_source_model_rate_reset_cohort_seed_subgroup_extensions_closed': True,
        'pure_helpers_new_genuine_purposes_allowed': True,
        'report': 'reports/E2232_VOCABULARY_STATE_REPORT.md', 'certified_intermediate_breakthrough': False,
        'goal_status': 'ACTIVE', 'latest_core_used_percent': 80, 'latest_core_remaining_percent': 20})
    print(json.dumps({'status': 'CLOSED', 'outcome': data['outcome'], 'physical_group_union': summary['physical_group_union'], 'all_integrity_checks': 'PASS'}))


if __name__ == '__main__':
    main()
