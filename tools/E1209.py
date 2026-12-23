"""Exact inventory and endpoint-conditioned repeat expectations."""

from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as base, E1194 as archive, E1207 as copy

OUT = 'results/E1209'
LAGS = ('near', 'far')


def equality(words, audit):
    n = len(words)
    if n < 2:
        return Fraction(0)
    if audit:
        return Fraction(sum(a == b for a, b in combinations(words, 2)), math.comb(n, 2))
    return Fraction(sum(c * (c - 1) for c in Counter(words).values()), n * (n - 1))


def reference(words, audit):
    labels = [(w[0], w[-1]) for w in words]
    bins = defaultdict(list)
    for key, word in zip(labels, words):
        bins[key].append(word)
    conditional = {k: equality(v, audit) for k, v in bins.items()}
    k = len(words)
    inventory = (k - 2) * equality(words, audit)
    results = {}
    for lag, name in enumerate(LAGS, 1):
        probabilities = [conditional[labels[i]] if labels[i] == labels[i - lag] else Fraction(0) for i in range(2, k)]
        results[name] = dict(observed=sum(words[i] == words[i - lag] for i in range(2, k)),
                             inventory=inventory, endpoint=sum(probabilities, Fraction(0)),
                             mutable=sum(0 < p < 1 for p in probabilities))
    return results


def prepare(frame, prior, audit):
    lines, excluded = base.project(frame, audit)
    assert excluded == prior['excluded']
    old = {r['source_index']: r for r in prior['rows']}
    assert len(old) == len(lines)
    rows = []
    group_mutable = Counter({line['group']: 0 for line in lines})
    for line in lines:
        previous = old[line['source_index']]
        assert all(previous[key] == line[key] for key in ('group', 'locus'))
        encoded = json.dumps(line['events'], separators=(',', ':')).encode('ascii')
        digest = hashlib.sha256(encoded).hexdigest()
        assert digest == previous['event_sha256']
        words, _ = copy.cut(line['events'], audit)
        assert len(words) == line['supplied_tail_words'] and len(words) - 2 == previous['opportunities']
        effects = reference(words, audit)
        for name, effect in effects.items():
            assert effect['observed'] == previous['observed'][name]
            group_mutable[line['group']] += effect['mutable']
            effect['baseline'] = previous['expected'][name]
        rows.append(dict(source_index=line['source_index'], group=line['group'], locus=line['locus'],
                         opportunities=len(words)-2, event_sha256=digest, effects=effects))
    total = sum(group_mutable.values())
    groups = sum(n > 0 for n in group_mutable.values())
    return rows, excluded, dict(mutable=total, groups=groups, by_group=dict(group_mutable), ready=total >= 20 and groups >= 8)


def totals(rows):
    result = {}
    for name in LAGS:
        effects = [r['effects'][name] for r in rows]
        observed = sum(r['observed'] for r in effects)
        baseline = math.fsum(r['baseline'] for r in effects)
        inventory = sum((r['inventory'] for r in effects), Fraction(0))
        endpoint = sum((r['endpoint'] for r in effects), Fraction(0))
        components = [float(inventory) - baseline, float(endpoint - inventory), float(observed - endpoint)]
        assert abs(math.fsum(components) - (observed - baseline)) < 1e-9
        result[name] = dict(observed=observed, baseline=baseline, inventory=str(inventory), endpoint=str(endpoint),
                            mutable=sum(r['mutable'] for r in effects), decomposition=components)
    return dict(lines=len(rows), opportunities=sum(r['opportunities'] for r in rows), lags=result)


def analyze(rows, view_index, audit):
    by_group = defaultdict(list)
    for row in rows:
        by_group[row['group']].append(row)
    contrasts = {}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    for name in (*LAGS, 'combined'):
        lags = LAGS if name == 'combined' else (name,)
        values = [dict(group=g, glyphs=len(rs), gain_bits=float(sum((r['effects'][lag]['observed'] -
                   r['effects'][lag]['endpoint'] for r in rs for lag in lags), Fraction(0)))) for g, rs in sorted(by_group.items())]
        contrasts[name] = dict(groups=values, bootstrap=sampler(values, 1209000 + view_index))
    return contrasts


def decision(summaries):
    primary = [r['combined'] for r in summaries.values()]
    if all(r['mean'] > .01 and r['low'] > 0 for r in primary):
        return 'EXCESS_AFTER_ENDPOINTS'
    if all(r['mean'] < -.01 and r['high'] < 0 for r in primary):
        return 'DEFICIT_AFTER_ENDPOINTS'
    if all(r['low'] >= -.01 and r['high'] <= .01 for r in primary):
        return 'WITHIN_MARGIN'
    return 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1209_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/')) and base.sha(path) == digest
    if audit:
        old = base.load(f'{OUT}/producer_complete.json')
        for path, digest in old['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    allowed = dict(reg['sources'], **reg['archives'][phase])
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, prepared, summaries, supports, observed = [], {}, {}, {}, {}, {}
    output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    def read(path):
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(archive.read_once(path, allowed[path]))

    def output(name, value):
        nonlocal output_bytes
        path = f'{OUT}/{phase}/{name}.json.gz'
        if audit:
            base.near(value, base.readgz(f'{OUT}/producer/{name}.json.gz'), name)
        base.write(path, value, True)
        outputs[path] = base.sha(path)
        output_bytes += (ROOT / path).stat().st_size
        budget()

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        old_totals = base.load('data/metadata/E1208_exposure_and_closure.json')[phase]['totals']
        for view in base.VIEWS:
            frame = read(f'results/E1165/v1/{view}/frame.json.gz')
            base.validate_frame(frame, split, folds, base.ALPHABET)
            original = read(f'results/E1208/{phase}/{view}.json.gz')
            rows, excluded, supports[view] = prepare(frame, original, audit)
            observed[view] = totals(rows)
            for key in ('lines', 'opportunities'):
                assert observed[view][key] == old_totals[view][key]
            for lag in LAGS:
                assert observed[view]['lags'][lag]['observed'] == old_totals[view]['observed'][lag]
            prepared[view] = rows
            serialized = [dict(row, effects={lag: {k: str(v) if isinstance(v, Fraction) else v for k, v in values.items()}
                                             for lag, values in row['effects'].items()}) for row in rows]
            output(f'{view}_projection', dict(excluded=excluded, rows=serialized, support=supports[view], totals=observed[view]))
        outcome = 'UNASSESSABLE_ORDER_SUPPORT'
        if all(r['ready'] for r in supports.values()):
            for i, view in enumerate(base.VIEWS):
                result = analyze(prepared[view], i, audit)
                output(view, result)
                summaries[view] = {key: value['bootstrap']['summary'] for key, value in result.items()}
            outcome = decision(summaries)
        assert set(consumed) == set(allowed)
        if audit:
            assert outcome == old['outcome']
            base.near(summaries, old['summaries'], 'summaries')
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries, totals=observed,
                       support=supports, seconds=time.monotonic() - start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k not in ('outputs', 'support')}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
