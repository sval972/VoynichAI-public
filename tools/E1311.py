"""Transport the frozen visible-tail spelling variant comparison."""

import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1307 as scope, E1310 as train

base, archive, variant = train.base, train.archive, train.variant
OUT = 'results/E1311'
REG = 'data/metadata/E1311_registration.json'
AUTH = 'data/metadata/E1311_standing_authority_application.json'
PRIOR = 'data/metadata/E1307_exposure_and_closure.json'
IDENTITY_FIELDS = {'source_index', 'locus', 'page', 'group', 'fold', 'K',
                   'original_derived_start', 'original_derived_end_exclusive'}
TARGET_FIELDS = IDENTITY_FIELDS | {'word_index', 'length', 'donor_count', 'previous_locus'}
SCORE_FIELDS = TARGET_FIELDS | {'observed', 'expected', 'scores'}


def frozen_inputs(phase):
    reg, grant, auth = base.load(REG), base.load(scope.transport.GRANT), base.load(AUTH)
    scope.check_scope(reg, grant, auth)
    assert auth['registration_sha256'] == base.sha(REG)
    assert auth['standing_grant_sha256'] == base.sha(scope.transport.GRANT)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    assert set(reg['archives'][phase]) == {p for view in base.VIEWS for p in scope.archive_paths(phase, view)}
    return grant, reg['archives'][phase]


def redact(result):
    for row in result.get('scored', ()):
        del row['target'], row['context']
    for row in result['excluded']:
        assert set(row) == IDENTITY_FIELDS - {'fold'} | {'reason'}
    for row in result['eligible']:
        assert set(row) == TARGET_FIELDS
    for row in result.get('scored', ()):
        assert set(row) == SCORE_FIELDS


def run(audit, grant, split, read, budget, expected_lines, old_support):
    phase = 'auditor' if audit else 'producer'
    prepared = {}
    for view in base.VIEWS:
        rows, excluded = scope.project(read(scope.val_path(view)), grant, split, audit, expected_lines[view])
        result, cases = train.prepare(rows, excluded, old_support[view], budget)
        original, aged = [json.loads(read(path)) for path in scope.archive_paths(phase, view)]
        scope.check_fit_groups(original, aged, split, grant)
        prepared[view] = result, cases, original, aged
    results = {view: row[0] for view, row in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, row) in enumerate(prepared.items()):
            summaries[view] = variant.evaluate(*row, audit, 20000+i, budget)
    for result in results.values():
        redact(result)
    return dict(outcome=variant.decide(summaries), results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    grant, archives = frozen_inputs(phase)
    split = base.load(scope.SPLIT)
    assert all(split[group]['split'] == 'validation' for group in grant['groups'])
    assert set(grant['pages']) == {p for group in grant['groups'] for p in split[group]['pages']}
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
        reader = scope.transport.read_once if path in grant['sources'] else archive.read_once
        return reader(path, allowed[path])

    try:
        expected_lines = {view: scope.transport.EXPECTED[view][1] for view in base.VIEWS}
        result = run(audit, grant, split, read, budget, expected_lines, base.load(PRIOR)[phase]['support'])
        assert set(consumed) == set(allowed)
        if audit:
            base.near(result, base.readgz(producer_path), 'redacted variant transport')
        path = f'{OUT}/{phase}.json.gz'
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
        receipt = variant.geometry_tools.receipt(result, audit, outputs, consumed, time.monotonic()-start)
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
