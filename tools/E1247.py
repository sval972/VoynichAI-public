"""Frozen q-lag transport on the exact standing derived-VAL scope."""

from collections import Counter
import io
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1194 as transport, E1245 as lag

base = lag.base
OUT = 'results/E1247'
REG = 'data/metadata/E1247_registration.json'
AUTH = 'data/metadata/E1247_standing_authority_application.json'
SCOPE = ('sources', 'groups', 'pages')


def prepare(stream, grant, split, audit):
    parser = transport.oracle.project if audit else transport.production.project
    original = parser(stream, grant, split, base.ALPHABET)
    rows, excluded = transport.segment_rows(original, audit)
    ledger, strata = [], {}
    for identity, words in rows:
        for i, word in enumerate(words):
            role = 'LAST' if i == len(words)-1 else 'FOURTH' if i == 2 else 'INTERIOR'
            q = word[0] == 'q'
            skeleton = tuple(word[1:] if q else word)
            donors = words[i-2:i] if audit and i >= 2 else None
            near = (donors[1][-1] if donors else words[i-1][-1]) == 'y' if i >= 1 else None
            far = (donors[0][-1] if donors else words[i-2][-1]) == 'y' if i >= 2 else None
            status = ('TOO_EARLY' if far is None else 'EMPTY_BASE' if not skeleton
                      else 'CONCORDANT' if near == far else 'DISCORDANT')
            ledger.append(dict(source_index=identity['source_index'], locus=identity['locus'],
                               page=identity['page'], group=identity['group'], position=i+1, role=role,
                               q=q, near_y=near, far_y=far, status=status))
            if status != 'DISCORDANT':
                continue
            assert word[-1] == skeleton[-1]
            key = identity['page'], skeleton, role
            record = strata.setdefault(key, dict(group=identity['group'], counts=Counter()))
            assert record['group'] == identity['group']
            record['counts'][('last_' if near else 'interior_')+('m' if q else 'r')] += 1
    formatted = []
    for (page, skeleton, role), row in sorted(strata.items()):
        counts = {cell: row['counts'][cell] for cell in lag.reference.CELLS}
        n = sum(counts.values())
        q = counts['interior_m']+counts['last_m']
        near = counts['last_r']+counts['last_m']
        formatted.append(dict(key=[page, list(skeleton), role], group=row['group'], n=n, counts=counts,
                              variable=0 < q < n and 0 < near < n))
    live = [row for row in formatted if row['variable']]
    n = sum(row['n'] for row in live)
    groups = len({row['group'] for row in live})
    support = dict(discordant=sum(row['n'] for row in formatted), variable=n, strata=len(live), groups=groups,
                   passes=n >= 30 and len(live) >= 6 and groups >= 4)
    return dict(ledger=ledger, strata=formatted, excluded=excluded, support=support,
                original_lines=len(original), admitted_lines=len(rows),
                original_groups=sorted({row['group'] for row in original}))


def authorized():
    grant, reg, auth = base.load(transport.GRANT), base.load(REG), base.load(AUTH)
    assert auth['status'] == 'APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY' and auth['not_a_new_human_reply'] is True
    assert all(grant[key] == reg[key] == auth[key] for key in SCOPE)
    assert grant['requires_documented_frozen_routine_test'] is True
    assert grant['no_expansion_of_sources_roles_or_external_actions'] is True
    assert grant['no_raw_images_STA_other_VAL_FINAL_provider_TEST'] is True
    assert grant['old_scopes_and_failures_unchanged'] is True
    assert len(grant['groups']) == 17 and len(grant['pages']) == 34 and 'f57' not in grant['groups']
    assert set(grant['sources']) == {f'results/E1111/v1/{view}/occurrences.jsonl.gz' for view in base.VIEWS}
    assert reg['passes_per_file'] == auth['passes_per_file'] == dict(producer=1, auditor=1)
    assert grant['per_study_maximum'] == dict(producer_passes_per_file=1, auditor_passes_per_file=1)
    assert auth['registration_sha256'] == base.sha(REG) and auth['standing_grant_sha256'] == base.sha(transport.GRANT)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('tools/', 'src/', 'tests/', 'data/metadata/', 'experiments/', 'logs/'))
        assert base.sha(path) == digest
    return grant


def run(audit, grant, split, read, write, prior=None):
    """Shared scoring path. The production adapter alone can read protected files."""
    results = {}
    for view in base.VIEWS:
        with io.BytesIO(read(view)) as stream:
            value = prepare(stream, grant, split, audit)
        assert value['original_groups'] == sorted(grant['groups'])
        results[view] = value
    outcome = 'UNASSESSABLE_LAG_SUPPORT'
    if all(value['support']['passes'] for value in results.values()):
        outcome = lag.evaluate(results, audit)
    for view, value in results.items():
        if prior is not None:
            base.near(value, prior(view), view)
        write(view, value)
    return dict(outcome=outcome, support={view: r['support'] for view, r in results.items()},
                population={view: {k: r[k] for k in ('original_lines', 'admitted_lines', 'original_groups')}
                            for view, r in results.items()},
                summaries={view: {k: v for k, v in r['effect'].items() if k != 'distribution'}
                           for view, r in results.items() if 'effect' in r})


def main(audit):
    phase = 'auditor' if audit else 'producer'
    grant = authorized()
    split = base.load('data/metadata/folio_split.json')
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['status'] == 'COMPLETE'
        for path, digest in producer['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=grant['sources'], one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def read(view):
        path = f'results/E1111/v1/{view}/occurrences.jsonl.gz'
        assert path not in consumed
        base.write(f'{OUT}/{phase}/{view}_source_started.json', dict(path=path, digest=grant['sources'][path]))
        consumed.append(path)
        return transport.read_once(path, grant['sources'][path])

    def write(view, value):
        path = f'{OUT}/{phase}/{view}.json.gz'
        base.write(path, value, True)
        outputs[path] = base.sha(path)
        assert time.monotonic()-start < 300 and (ROOT/path).stat().st_size <= 16*1024**2

    try:
        prior = (lambda view: base.readgz(f'{OUT}/producer/{view}.json.gz')) if audit else None
        result = run(audit, grant, split, read, write, prior)
        assert set(consumed) == set(grant['sources'])
        if audit:
            base.near(result, {k: producer[k] for k in result}, 'receipt')
        receipt = dict(result, status='AUDIT_PASS' if audit else 'COMPLETE', outputs=outputs,
                       sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


def fixture_check():
    from tests.test_q_lag_transport import fixture
    grant, split, sources = fixture()
    saved = {}
    producer = run(False, grant, split, sources.__getitem__,
                   lambda view, result: saved.update({view: json.loads(json.dumps(result))}))
    auditor = run(True, grant, split, sources.__getitem__, lambda *_: None, saved.__getitem__)
    assert producer == auditor and producer['outcome'] == 'IMMEDIATE_LAG_SUPPORTED'
    print('Real entry point, invented protected-schema round trip and both scoring phases passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main('--audit' in sys.argv)
