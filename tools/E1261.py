"""Check only the saved numeric output of the incomplete E1260 execution."""

from collections import defaultdict
from fractions import Fraction
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1260 as frozen

base, opened = frozen.base, frozen.opened
OUT = 'results/E1261'
SOURCE = 'results/E1260/producer.json.gz'
FAILURE = 'results/E1260/producer_original_failure.json'
NAMES = frozen.NAMES


def identity(row):
    return tuple(row[k] for k in ('group', 'fold', 'source_index', 'position', 'locus'))


def reconstruct(result, prior, index):
    support = result['support']
    rows = {identity(r): r for r in result['ledger'] if r['disposition'] == 'VARIABLE'}
    assert len({identity(r) for r in result['ledger']}) == len(result['ledger'])
    for row in result['ledger']:
        assert row['disposition'] == ('VARIABLE' if row['variants'] > 1 else 'FIXED_EDGE_SINGLETON')
        assert not row['clock_variable'] or row['variants'] > 1
    assert len(result['ledger']) == support['original_variable'] == prior['words']
    assert len(rows) == support['fixed_edge_words'] == prior['interior_variable_words']
    assert len({r['group'] for r in rows.values()}) == support['groups'] == prior['interior_variable_groups']
    assert support['classes'] == prior['interior_variable_classes']
    clock = [r for r in rows.values() if r['clock_variable']]
    assert len(clock) == support['clock_words']
    assert len({r['group'] for r in clock}) == support['clock_groups']
    assert support['passes'] == (len(rows) >= 30 and support['groups'] >= 8 and support['classes'] >= 12
                                and len(clock) >= 15 and support['clock_groups'] >= 6)
    if not support['passes']:
        assert 'scored' not in result and 'contrasts' not in result
        return {}
    if 'scored' not in result:
        assert 'contrasts' not in result
        return {}
    by_group = defaultdict(list)
    for row in result['scored']:
        key = identity(row)
        expected = rows.pop(key)
        assert all(row[k] == value for k, value in expected.items())
        models = [[Fraction(v) for v in law] for law in row['probabilities']]
        assert len(models) == 3 and all(len(p) == row['variants'] and min(p) > 0 and sum(p) == 1 for p in models)
        i = row['candidate']
        assert 0 <= i < row['variants']
        p, s, e = [model[i] for model in models]
        gains = dict(zip(NAMES, map(frozen.ordering.bits, (e/s, e/p, s/p)), strict=True))
        base.near(gains, row['gains'], 'candidate')
        by_group[row['group']].append(gains)
    assert not rows
    groups = [dict(group=group, words=len(values), sums={k: fsum(v[k] for v in values) for k in NAMES})
              for group, values in sorted(by_group.items())]
    base.near(groups, result['groups'], 'groups')
    summary = {}
    for name in NAMES:
        bootstrap = base.reference_bootstrap([dict(gain_bits=g['sums'][name], glyphs=g['words']) for g in groups],
                                             1260000+index)
        base.near(bootstrap, result['contrasts'][name], 'contrast '+name)
        summary[name] = bootstrap['summary']
    return summary


def verify(saved, prior):
    assert set(saved['results']) == set(base.VIEWS)
    summaries = {view: reconstruct(saved['results'][view], prior[view], i) for i, view in enumerate(base.VIEWS)}
    if all(v['support']['passes'] for v in saved['results'].values()):
        assert all(summaries.values())
        outcome = frozen.decision(summaries)
    else:
        assert not any(summaries.values())
        outcome, summaries = 'UNASSESSABLE_INTERIOR_CLOCK_SUPPORT', {}
    assert outcome == saved['outcome']
    base.near(summaries, saved['summaries'], 'summaries')
    return dict(saved_outcome=outcome, summaries=summaries,
                support={view: r['support'] for view, r in saved['results'].items()})


def main():
    reg = base.load('data/metadata/E1261_registration.json')
    failure = base.load(FAILURE)
    assert failure['error_type'] == 'KeyError' and failure['remaining_passes_retired']
    assert reg['sources'] == failure['outputs'] and set(reg['sources']) == {SOURCE}
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'tests/', 'logs/')) or path == FAILURE
        assert base.sha(path) == digest
    prior = base.load('data/metadata/E1259_exposure_and_closure.json')['producer']['summaries']
    base.write(f'{OUT}/started.json', dict(sources=reg['sources'], one_pass_only=True))
    start = time.monotonic()
    try:
        saved = json.loads(opened.archive.read_once(SOURCE, reg['sources'][SOURCE]))
        result = verify(saved, prior)
        assert time.monotonic()-start < 120
        receipt = dict(result, status='NUMERIC_PASS', seconds=time.monotonic()-start,
                       numeric_passes_closed=1, original_source_audit='RETIRED', source=SOURCE)
        base.write(f'{OUT}/complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   source=SOURCE, remaining_passes_retired=True))
        raise


def fixture_check():
    from tests.test_word_interior_clocks import fixture
    owned = fixture()
    saved = frozen.run(False, lambda _: owned, lambda: None)
    prior = {view: dict(words=r['support']['original_variable'],
                        interior_variable_words=r['support']['fixed_edge_words'],
                        interior_variable_groups=r['support']['groups'],
                        interior_variable_classes=r['support']['classes'])
             for view, r in saved['results'].items()}
    assert verify(json.loads(json.dumps(saved)), prior)['saved_outcome'] == saved['outcome']
    print('Invented saved-output verification and real fixture entry passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main()
