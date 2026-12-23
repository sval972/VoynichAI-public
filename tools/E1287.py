"""Attribute matched variant counts to fixed-length line inventories."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
from math import comb, fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1207 as copy, E1282 as identity, E1286 as prior

base, archive = prior.base, prior.archive
OUT = 'results/E1287'
LAGS = ('near', 'far')


def distance(a, b):
    return sum(left != right for left, right in zip(a, b, strict=True))


def reference(words, audit):
    if audit:
        favorable = sum(distance(a, b) in (1, 2) for a, b in combinations(words, 2))
    else:
        counts = Counter(words)
        favorable = sum(counts[a]*counts[b] for a, b in combinations(counts, 2)
                        if distance(a, b) in (1, 2))
    return Fraction(favorable, comb(len(words), 2))


def prepare(frame, old, audit, budget):
    lines, excluded = base.project(frame, audit)
    raw = {row['source_index']: row['line'] for row in frame}
    assert excluded == old['excluded'] and len(lines) == old['support']['lines']
    prior_rows = {(r['source_index'], r['word_index']): r for r in old['scored']}
    rows, groups, mutable_groups = [], set(), set()
    dispositions = Counter()
    mutable = 0
    for line in lines:
        budget()
        ident = {k: line[k] for k in identity.IDENTITY}
        first = tuple(base.segment(raw[line['source_index']].split(' ', 1)[0], audit))
        assert first[-1] == line['events'][0][0][0]
        tail, _ = copy.cut(line['events'], audit)
        assert len(tail) == line['supplied_tail_words']
        words = [first, *tail]
        bins = defaultdict(list)
        for word in words:
            bins[len(word)].append(word)
        cache = {}
        for i, (far, near, target) in enumerate(zip(words, words[1:], words[2:]), 2):
            n = len(target)
            if len(far) != n or len(near) != n:
                dispositions['DIFFERENT_LENGTH'] += 1
                continue
            if n < 3:
                dispositions['TOO_SHORT'] += 1
                continue
            dispositions['ELIGIBLE'] += 1
            groups.add(line['group'])
            seen = prior_rows.pop((line['source_index'], i))
            entry = dict(ident, word_index=i, length=n)
            assert all(seen[k] == v for k, v in entry.items())
            assert all(tuple(seen[k]) == v for k, v in dict(near=near, far=far, target=target).items())
            observed = dict(near=distance(near, target), far=distance(far, target))
            assert observed == seen['observed']
            if n not in cache:
                cache[n] = reference(bins[n], audit)
            probability = cache[n]
            if 0 < probability < 1:
                mutable += 1
                mutable_groups.add(line['group'])
            rows.append(dict(entry, observed={k: observed[k] in (1, 2) for k in LAGS},
                             baseline={k: fsum(seen['expected'][k][1:]) for k in LAGS},
                             inventory=str(probability), bin_size=len(bins[n])))
    assert not prior_rows and len(rows) == old['support']['cases']
    assert len(groups) == old['support']['groups'] and dispositions == old['support']['dispositions']
    assert [{k: r[k] for k in (*identity.IDENTITY, 'word_index', 'length')} for r in rows] == old['eligible']
    return dict(rows=rows, excluded=excluded,
                support=dict(lines=len(lines), cases=len(rows), groups=len(groups), mutable=mutable,
                             mutable_groups=len(mutable_groups), dispositions=dict(dispositions),
                             passes=mutable >= 40 and len(mutable_groups) >= 12))


def totals(rows):
    observed = {k: sum(row['observed'][k] for row in rows) for k in LAGS}
    baseline = {k: fsum(row['baseline'][k] for row in rows) for k in LAGS}
    inventory = sum((Fraction(row['inventory']) for row in rows), Fraction(0))
    result = {}
    for k in LAGS:
        increment = float(inventory) - baseline[k]
        remainder = observed[k] - inventory
        assert abs(increment + float(remainder) - (observed[k] - baseline[k])) < 1e-10
        result[k] = dict(observed=observed[k], baseline=baseline[k], inventory=str(inventory),
                         increment=increment, remainder=str(remainder))
    return result


def analyze(rows, audit, index):
    groups = defaultdict(list)
    for row in rows:
        observed = Fraction(sum(row['observed'].values()), 2)
        groups[row['group']].append(observed - Fraction(row['inventory']))
    data = [dict(group=g, glyphs=len(rs), gain_bits=float(sum(rs))) for g, rs in sorted(groups.items())]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    return dict(groups=data, bootstrap=sampler(data, 1287000+index))


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_INVENTORY_ORDER_SUPPORT'
    if all(r['mean'] > .03 and r['low'] > 0 for r in summaries.values()):
        return 'EXCESS_AFTER_INVENTORY'
    if all(r['mean'] < -.03 and r['high'] < 0 for r in summaries.values()):
        return 'DEFICIT_AFTER_INVENTORY'
    if all(r['low'] >= -.03 and r['high'] <= .03 for r in summaries.values()):
        return 'WITHIN_INVENTORY_MARGIN'
    return 'UNRESOLVED'


def run(audit, read, old, budget):
    assert old['outcome'] == 'UNRESOLVED' and set(old['results']) == set(base.VIEWS)
    results = {}
    for view in base.VIEWS:
        result = prepare(read(view), old['results'][view], audit, budget)
        result['totals'] = totals(result['rows'])
        results[view] = result
    summaries = {}
    if all(result['support']['passes'] for result in results.values()):
        for i, (view, result) in enumerate(results.items()):
            result['order_residual'] = analyze(result['rows'], audit, i)
            summaries[view] = result['order_residual']['bootstrap']['summary']
    return dict(outcome=decide(summaries), results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1287_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    archive_path = f'results/E1286/{phase}.json.gz'
    paths = {archive_path}
    assert paths == set(reg['archives'][phase])
    allowed = dict(reg['sources'], **reg['archives'][phase])
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if preflight_only:
        print(f'{phase}: all frozen metadata bindings and input paths qualified')
        return
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['status'] == 'COMPLETE'
        assert producer['outputs'] == {producer_path: base.sha(producer_path)}
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()-start < 300

    def take(path):
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(archive.read_once(path, allowed[path]))

    def read(view):
        frame = take(f'results/E1165/v1/{view}/frame.json.gz')
        base.validate_frame(frame, split, folds, base.ALPHABET)
        return frame

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, take(archive_path), budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'line variant inventory')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
        phase_receipt = prior.prior.receipt(result, audit, outputs, consumed, time.monotonic()-start)
        if audit:
            keys = ('outcome', 'support', 'summaries')
            base.near({k: phase_receipt[k] for k in keys}, {k: producer[k] for k in keys}, 'receipt')
        base.write(f'{OUT}/{phase}_complete.json', phase_receipt)
        print(json.dumps(phase_receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)
