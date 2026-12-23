"""Compare directional agreement and confidence at identical group coverage."""

from collections import defaultdict
import heapq
import json
import math
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1228 as opened

base = opened.base
OUT = 'results/E1239'
DIRECTIONS = ('forward', 'reverse')
METRICS = ('agreement', 'forward', 'reverse', 'forward_gain', 'reverse_gain')


def choices(rows, audit):
    agreement = set()
    ranked = {name: [] for name in DIRECTIONS}
    for row in rows:
        i = row['source_index']
        a, b = (row['predictions'][name] for name in DIRECTIONS)
        if not a['tied'] and not b['tied'] and a['cuts'] == b['cuts']:
            agreement.add(i)
        for name, pred in zip(DIRECTIONS, (a, b), strict=True):
            if not pred['tied']:
                ranked[name].append((-round(pred['log_top'], 10), i))
    n = len(agreement)
    result = dict(agreement=agreement)
    for name, values in ranked.items():
        top = heapq.nsmallest(n, values) if audit else sorted(values)[:n]
        assert len(top) == n
        result[name] = {i for _, i in top}
    return result


def score_group(rows, audit):
    selected = choices(rows, audit)
    scored = []
    for row in rows:
        i = row['source_index']
        true = row['true']
        n = row['glyphs']
        assert true == sorted(set(true)) and all(0 < cut < n for cut in true)
        assert len(true) >= 2
        exact = {}
        for name in DIRECTIONS:
            pred = row['predictions'][name]
            cuts = pred['cuts']
            assert math.isfinite(pred['log_top']) and pred['log_top'] <= 1e-8
            assert pred['tied'] == (cuts is None)
            if cuts is not None:
                assert cuts == sorted(set(cuts)) and all(0 < cut < n for cut in cuts)
                assert pred['count'] == len(cuts)+1 and len(cuts) >= 2
            exact[name] = cuts == true
            assert exact[name] == pred['exact']
        accepted = {name: i in ids for name, ids in selected.items()}
        success = dict(agreement=accepted['agreement'] and exact['forward'],
                       **{name: accepted[name] and exact[name] for name in DIRECTIONS})
        if accepted['agreement']:
            assert exact['forward'] == exact['reverse']
        scored.append(dict(source_index=i, group=row['group'], accepted=accepted, success=success))
    n = len(selected['agreement'])
    wins = {name: sum(row['success'][name] for row in scored) for name in selected}
    changed = {name: selected[name] != selected['agreement'] for name in DIRECTIONS}
    return scored, dict(lines=len(rows), accepted=n, wins=wins, changed=changed)


def evaluate(archived, index, audit):
    rows_by_group = defaultdict(list)
    seen = set()
    for row in archived['rows']:
        i = row['source_index']
        assert i not in seen
        seen.add(i)
        rows_by_group[row['group']].append(row)
    old_groups = {row['group']: row for row in archived['groups']}
    assert old_groups.keys() == rows_by_group.keys()
    rows, groups = [], []
    for group, records in sorted(rows_by_group.items()):
        old = old_groups[group]
        assert len(records) == old['lines']
        for name in DIRECTIONS:
            assert sum(row['predictions'][name]['exact'] for row in records) == old['exact'][name]
        scored, evidence = score_group(records, audit)
        rows.extend(scored)
        groups.append(dict(group=group, **evidence))
    assert len(rows) == archived['totals']['lines'] and len(groups) == archived['totals']['groups']
    positive = [row for row in groups if row['accepted']]
    changed = sum(any(row['changed'].values()) for row in groups)
    support = dict(positive=len(positive), changed=changed, passes=len(positive) >= 25 and changed >= 15)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    if positive:
        for name in METRICS:
            terms = []
            for row in positive:
                wins = row['wins']
                value = wins['agreement'] - wins[name.removesuffix('_gain')] if name.endswith('_gain') else wins[name]
                terms.append(dict(glyphs=row['accepted'], gain_bits=value))
            contrasts[name] = sampler(terms, 1239000 + index)
    accepted = sum(row['accepted'] for row in groups)
    coverage = dict(accepted=accepted, lines=len(rows), pooled=accepted/len(rows),
                    equal_group=math.fsum(row['accepted']/row['lines'] for row in groups)/len(groups))
    precision = contrasts.get('agreement', {}).get('summary', {})
    benchmark = coverage['pooled'] >= .25 and precision.get('mean', 0.) >= .65 and precision.get('low', 0.) > .60
    return dict(rows=rows, groups=groups, support=support, coverage=coverage, benchmark=benchmark, contrasts=contrasts)


def decision(support, summaries):
    if not all(row['passes'] for row in support.values()):
        return 'UNASSESSABLE_SELECTION'
    gains = [row[f'{name}_gain'] for row in summaries.values() for name in DIRECTIONS]
    if all(row['mean'] > .02 and row['low'] > 0 for row in gains):
        return 'AGREE_IMPROVES'
    if all(row['low'] >= -.02 and row['high'] <= .02 for row in gains):
        return 'EQUIVALENT'
    return 'UNRESOLVED'



def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1239_registration.json')
    assert reg['sources'] == {} and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        for path, digest in producer['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    allowed = dict(reg['sources'], **reg['archives'][phase])
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, summaries, coverages, benchmarks, supports = [], {}, {}, {}, {}, {}
    output_bytes = 0

    def budget():
        assert time.monotonic() - start < 120 and output_bytes < 32 * 1024**2

    def read(path):
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(opened.archive.read_once(path, allowed[path]))

    try:
        for index, view in enumerate(base.VIEWS):
            archived = read(f'results/E1238/{phase}/{view}.json.gz')
            result = evaluate(archived, index, audit)
            coverages[view] = result['coverage']
            benchmarks[view] = result['benchmark']
            supports[view] = result['support']
            summaries[view] = {name: item['summary'] for name, item in result['contrasts'].items()}
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), view)
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        outcome = decision(supports, summaries)
        assert set(consumed) == set(allowed)
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome']
            base.near(coverages, producer['coverage'], 'coverage')
            assert benchmarks == producer['benchmark'] and supports == producer['support']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       coverage=coverages, benchmark=benchmarks, support=supports, seconds=time.monotonic() - start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
