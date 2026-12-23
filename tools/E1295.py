"""Compare witness direction scores on shared line-chain opportunities."""

from collections import defaultdict
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1293 as prior

base, archive = prior.base, prior.archive
OUT = 'results/E1295'
SOURCES = ('E1294',)
VIEWS = prior.NATIVE


def project(packet, budget):
    assert packet['outcome'] == 'UNRESOLVED'
    results, means = {}, {}
    for view in VIEWS:
        value = packet['results'][view]
        triples = {tuple(t) for t in value['triples']}
        assert len(triples) == value['support']['triples']
        rows, groups, seen = [], defaultdict(list), set()
        for row, eligible in zip(value['scored'], value['eligible'], strict=True):
            budget()
            assert all(row[k] == v for k, v in eligible.items())
            identity = (row['source_index'], row['word_index'])
            assert identity not in seen
            seen.add(identity)
            chain = (row['flanks'][0], row['locus'], row['flanks'][1])
            assert chain in triples
            n = row['matched_size']
            assert n == min(row['pool_sizes'])
            assert all(len(ids) == len(set(ids)) == n for ids in row['donor_indices'].values())
            gain = {}
            for name in ('preceding', 'following'):
                _, gain[name] = prior.score(row['side'][name], row['length'], n)
            effect = gain['preceding']-gain['following']
            base.near(gain, {k: row['gains'][k] for k in gain}, 'saved side gains')
            assert abs(effect-row['gains']['preceding_minus_following']) <= 1e-12
            group = row['group']
            groups[group].append(effect)
            rows.append(((group, *chain, row['length'], n), effect))
        assert len(groups) == value['support']['groups'] and len(rows) == value['support']['cases']
        mean = fsum(fsum(effects)/len(effects) for effects in groups.values())/len(groups)
        assert abs(mean-packet['summaries'][view]['preceding_minus_following']['mean']) <= 1e-12
        results[view], means[view] = rows, mean
    return results, means


def aggregate(rows, audit):
    if audit:
        cells = defaultdict(list)
        for key, gain in rows:
            cells[key].append(gain)
        return {k: (len(g), fsum(g)) for k, g in cells.items()}
    cells = defaultdict(lambda: (0, 0.))
    for key, gain in rows:
        n, total = cells[key]
        cells[key] = n+1, total+gain
    return dict(cells)


def prepare(rows, audit):
    left, right = [aggregate(rows[v], audit) for v in VIEWS]
    matched, by_group, chain = [], defaultdict(list), set()
    counts = dict.fromkeys(VIEWS, 0)
    for key in sorted(left.keys() & right.keys()):
        group, before, middle, after, length, size = key
        pairs = dict(zip(VIEWS, (left[key], right[key]), strict=True))
        weight = min(n for n, _ in pairs.values())
        means = {v: total/n for v, (n, total) in pairs.items()}
        for v, (n, _) in pairs.items():
            counts[v] += n
        chain.add((group, before, middle, after))
        by_group[group].append((weight, means))
        matched.append(dict(group=group, chain=[before, middle, after], length=length, donors=size,
                            counts={v: n for v, (n, _) in pairs.items()}, weight=weight))
    support = dict(cells=len(matched), chains=len(chain), groups=len(by_group), targets=counts,
                   unmatched={v: len(rows[v])-counts[v] for v in VIEWS},
                   passes=len(chain) >= 25 and len(by_group) >= 12 and min(counts.values()) >= 50)
    return dict(support=support, matched=matched), by_group


def evaluate(result, groups, audit):
    group_means = {}
    for g, values in sorted(groups.items()):
        weight = sum(w for w, _ in values)
        group_means[g] = {v: fsum(w*means[v] for w, means in values)/weight for v in VIEWS}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for name in (*VIEWS, 'difference'):
        data = []
        for group, values in group_means.items():
            effect = values[VIEWS[0]]-values[VIEWS[1]] if name == 'difference' else values[name]
            data.append(dict(group=group, glyphs=1, gain_bits=effect))
        contrasts[name] = sampler(data, 1295000)
    result.update(group_means=group_means, contrasts=contrasts)
    return {k: r['summary'] for k, r in contrasts.items()}


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_SHARED_FLANK_SUPPORT'
    row = summaries['difference']
    if row['mean'] > .02 and row['low'] > 0:
        return 'ZL_RESIDUAL'
    if row['mean'] < -.02 and row['high'] < 0:
        return 'IT_RESIDUAL'
    if row['low'] >= -.02 and row['high'] <= .02:
        return 'WITHIN_WITNESS_MARGIN'
    return 'UNRESOLVED'


def run(packet, audit, budget):
    rows, means = project(packet, budget)
    result, groups = prepare(rows, audit)
    summaries = evaluate(result, groups, audit) if result['support']['passes'] else {}
    return dict(result, unrestricted_means=means, summaries=summaries, outcome=decide(summaries))


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                support=result['support'], summaries=result['summaries'],
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1295_registration.json')
    assert reg['passes_per_file'] == dict(producer=1, auditor=1) and not reg['sources']
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    closures = {study: base.load(f'data/metadata/{study}_exposure_and_closure.json') for study in SOURCES}
    paths = {f'results/{study}/{phase}.json.gz' for study in SOURCES}
    allowed = reg['archives'][phase]
    expected = {p: digest for closure in closures.values() for p, digest in closure[phase]['outputs'].items()}
    assert set(allowed) == paths and allowed == expected
    if preflight_only:
        print(f'{phase}: all frozen metadata bindings and input paths qualified')
        return
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['status'] == 'COMPLETE' and producer['outputs'] == {producer_path: base.sha(producer_path)}
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()-start < 300

    def read(study):
        path = f'results/{study}/{phase}.json.gz'
        assert path in allowed and path not in consumed
        consumed.append(path)
        payload = json.loads(archive.read_once(path, allowed[path]))
        old = closures[study][phase]
        assert payload['outcome'] == old['outcome']
        base.near(payload['summaries'], old['summaries'], 'archived closure summaries')
        return payload

    try:
        result = run(read(SOURCES[0]), audit, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'shared flank direction')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
        phase_receipt = receipt(result, audit, outputs, consumed, time.monotonic()-start)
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
