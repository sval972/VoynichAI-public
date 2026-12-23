"""Transport the frozen visible-tail bridge contrast to the standing VAL scope."""

from hashlib import sha256
import io
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1194 as transport, E1306 as train

base, prior, archive = train.base, train.prior, train.archive
OUT = 'results/E1307'
REG = 'data/metadata/E1307_registration.json'
AUTH = 'data/metadata/E1307_standing_authority_application.json'
SPLIT = 'data/metadata/folio_split.json'
SCOPE = ('sources', 'groups', 'pages')


def val_path(view):
    return f'results/E1111/v1/{view}/occurrences.jsonl.gz'


def archive_paths(phase, view):
    return [f'results/{study}/{phase}/{view}.json.gz' for study in ('E1193', 'E1198')]


def check_scope(reg, grant, auth):
    assert auth['status'] == 'APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY'
    assert auth['not_a_new_human_reply'] is True
    assert all(grant[key] == reg[key] == auth[key] for key in SCOPE)
    assert len(grant['groups']) == 17 and not {'f2', 'f7', 'f57'} & set(grant['groups'])
    assert len(grant['pages']) == 34
    assert set(grant['pages']) == {group+face for group in grant['groups'] for face in ('r', 'v')}
    assert set(grant['sources']) == {val_path(view) for view in base.VIEWS}
    assert grant['per_study_maximum'] == dict(producer_passes_per_file=1, auditor_passes_per_file=1)
    assert reg['passes_per_file'] == auth['passes_per_file'] == dict(producer=1, auditor=1)
    for key in ('requires_documented_frozen_routine_test', 'no_expansion_of_sources_roles_or_external_actions',
                'no_raw_images_STA_other_VAL_FINAL_provider_TEST', 'old_scopes_and_failures_unchanged'):
        assert grant[key] is True


def frozen_inputs(phase):
    reg, grant, auth = base.load(REG), base.load(transport.GRANT), base.load(AUTH)
    check_scope(reg, grant, auth)
    assert auth['registration_sha256'] == base.sha(REG)
    assert auth['standing_grant_sha256'] == base.sha(transport.GRANT)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    paths = {p for view in base.VIEWS for p in archive_paths(phase, view)}
    assert paths == set(reg['archives'][phase])
    return grant, reg['archives'][phase]


def fit_index(group):
    return int.from_bytes(sha256(group.encode('ascii')).digest()[:8], 'big') % 5


def project(raw, grant, split, audit, expected_lines):
    parser = transport.oracle.project if audit else transport.production.project
    original = parser(io.BytesIO(raw), grant, split, base.ALPHABET)
    assert len(original) == expected_lines
    assert {r['group'] for r in original} == set(grant['groups'])
    rows, excluded = transport.segment_rows(original, audit)
    rows = [(dict(identity, fold=fit_index(identity['group'])), tuple(map(tuple, words)))
            for identity, words in rows]
    return rows, excluded


def check_fit_groups(original, aged, split, grant):
    for key in map(str, range(5)):
        for groups in (original['folds'][key]['groups'], aged['fits'][key]['groups']):
            assert groups and not set(groups).intersection(grant['groups'])
            assert all(split[group]['split'] == 'train' for group in groups)


def redact(result):
    for label in ('eligible', 'scored'):
        for row in result.get(label, ()):
            for key in ('donor', 'target', 'context'):
                del row[key]


def run(audit, grant, split, read, budget, expected_lines):
    phase = 'auditor' if audit else 'producer'
    prepared = {}
    for view in base.VIEWS:
        rows, excluded = project(read(val_path(view)), grant, split, audit, expected_lines[view])
        result, pairs = train.prepare(rows, excluded, budget)
        original, aged = [json.loads(read(path)) for path in archive_paths(phase, view)]
        check_fit_groups(original, aged, split, grant)
        prepared[view] = result, pairs, original, aged
    results = {view: row[0] for view, row in prepared.items()}
    summaries = {}
    if all(result['support']['passes'] for result in results.values()):
        for i, (view, row) in enumerate(prepared.items()):
            summaries[view] = prior.evaluate(*row, audit, 7000+i, budget)
    for result in results.values():
        redact(result)
    outcome = prior.decide(summaries) if summaries else 'UNASSESSABLE_VISIBLE_TAIL_TRANSPORT_SUPPORT'
    return dict(outcome=outcome, results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    grant, archives = frozen_inputs(phase)
    split = base.load(SPLIT)
    assert all(split[group]['split'] == 'validation' for group in grant['groups'])
    assert set(grant['pages']) == {page for group in grant['groups'] for page in split[group]['pages']}
    if preflight_only:
        print(f'{phase}: exact standing scope, split and frozen bindings verified')
        return
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['status'] == 'COMPLETE'
        assert producer['outputs'] == {producer_path: base.sha(producer_path)}
    allowed = dict(grant['sources'], **archives)
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()-start < 300

    def read(path):
        budget()
        assert path in allowed and path not in consumed
        name = Path(path).parent.name if path in grant['sources'] else Path(path).parts[1]+'_'+Path(path).name
        base.write(f'{OUT}/{phase}/{name}_source_started.json', dict(path=path, digest=allowed[path]))
        consumed.append(path)
        reader = transport.read_once if path in grant['sources'] else archive.read_once
        return reader(path, allowed[path])

    try:
        expected_lines = {view: transport.EXPECTED[view][1] for view in base.VIEWS}
        result = run(audit, grant, split, read, budget, expected_lines)
        assert set(consumed) == set(allowed)
        if audit:
            base.near(result, base.readgz(producer_path), 'redacted transport')
        path = f'{OUT}/{phase}.json.gz'
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
        receipt = prior.geometry_tools.receipt(result, audit, outputs, consumed, time.monotonic()-start)
        if audit:
            keys = ('outcome', 'support', 'summaries')
            base.near({k: receipt[k] for k in keys}, {k: producer[k] for k in keys}, 'receipt')
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise SystemExit(f'{phase}: original failure preserved ({type(error).__name__})') from None


if __name__ == '__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)
