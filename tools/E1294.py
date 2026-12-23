"""Compare directional variant gain on the two flanks of audited lines."""

from collections import Counter, defaultdict
import hashlib
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1212 as geometry, E1286 as mass, E1289 as earlier, E1291 as prior

base, archive = mass.base, mass.archive
OUT = 'results/E1294'
GEOMETRY = dict(zip(base.VIEWS, ((221, 70, 24), (1059, 744, 40)), strict=True))
SIDES = ('preceding', 'following')


def ranked_pools(words, locus):
    buckets = defaultdict(list)
    for i, word in enumerate(words):
        digest = hashlib.sha256(json.dumps([locus, i], separators=(',', ':')).encode()).digest()
        buckets[len(word)].append((digest, i, word))
    return {n: [(i, word) for _, i, word in sorted(rows)] for n, rows in buckets.items()}


def prepare(frame, link_rows, aged, split, folds, expected, audit, budget):
    lines, excluded = base.project(frame, audit)
    gate = geometry.readiness(link_rows, lines, split, folds, audit)
    assert tuple(gate[k] for k in ('links', 'n', 'groups')) == expected
    saved = {row['source_index']: row for row in aged['rows']}
    raw = {row['source_index']: row['line'] for row in frame}
    assert len(lines) == len(aged['rows']) == len(saved)
    admitted, words, pools = {}, {}, {}
    for line in lines:
        budget()
        index, locus = line['source_index'], line['locus']
        old = saved[index]
        assert all(old[k] == line[k] for k in geometry.IDENTITY)
        events = line['events']
        digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
        assert digest == old['event_sha256'] and len(events) == old['events']
        tail, _ = geometry.common.cut(events, audit)
        first = tuple(base.segment(raw[index].split(' ', 1)[0], audit))
        assert first[-1] == events[0][0][0] and len(tail) == old['supplied_tail_words']
        admitted[locus] = {k: line[k] for k in geometry.IDENTITY}
        words[locus] = [first, *tail]
        pools[locus] = ranked_pools(words[locus], locus)
    cases, groups, different_groups = [], set(), set()
    counts = Counter()
    distinct = 0
    for preceding, middle, following in gate['triples']:
        target_words = words[middle]
        ident = admitted[middle]
        for i, word in enumerate(target_words[1:], 1):
            budget()
            n = len(word)
            if n < 3:
                counts['TOO_SHORT'] += 1
                continue
            left, right = [pools[locus].get(n, []) for locus in (preceding, following)]
            size = min(len(left), len(right))
            if not size:
                counts['MISSING_LENGTH'] += 1
                continue
            counts['ELIGIBLE'] += 1
            donors = {side: [w for _, w in source[:size]] for side, source in zip(SIDES, (left, right), strict=True)}
            varies = earlier.different(*donors.values())
            group = ident['group']
            groups.add(group)
            if varies:
                distinct += 1
                different_groups.add(group)
            selected = {side: [j for j, _ in source[:size]] for side, source in zip(SIDES, (left, right), strict=True)}
            entry = dict(ident, word_index=i, length=n, flanks=[preceding, following],
                         pool_sizes=[len(left), len(right)], matched_size=size, donor_indices=selected, different=varies)
            cases.append((entry, word, target_words[i-1][-1], donors))
    support = dict(lines=len(lines), links=gate['links'], triples=gate['n'], triple_groups=gate['groups'],
                   cases=len(cases), groups=len(groups), distinct=distinct, distinct_groups=len(different_groups),
                   dispositions=dict(counts), passes=len(cases) >= 100 and len(groups) >= 12
                   and distinct >= 60 and len(different_groups) >= 10)
    return dict(support=support, excluded=excluded, triples=gate['triples'],
                eligible=[entry for entry, *_ in cases]), cases


def evaluate(result, cases, original, aged, audit, index, budget):
    models = {f: mass.spaces.frozen_models(original['folds'][str(f)], aged['fits'][str(f)], audit) for f in range(5)}
    fitting = {f: set(original['folds'][str(f)]['groups']) for f in range(5)}
    rows, groups, kernels, cache = [], defaultdict(list), {}, {}
    recurrence = mass.backward if audit else mass.forward
    for entry, target, context, donors in cases:
        budget()
        fold, group, n = entry['fold'], entry['group'], entry['length']
        assert group not in fitting[fold]
        if (fold, n) not in kernels:
            kernels[fold, n] = tuple(mass.factors(models[fold], n, base.AGE_CAP))
        context_id = mass.address.INDEX[context]

        def probability(donor):
            key = fold, context_id, donor
            if key not in cache:
                ids = tuple(mass.address.INDEX[glyph] for glyph in donor)
                p = recurrence(ids, context_id, kernels[fold, n])
                assert all(x > 0 for x in p) and fsum(p) <= 1 + 1e-12
                cache[key] = float(p[0]), fsum(p[1:])
            return cache[key]

        side = {name: prior.laws(target, donors[name], probability, audit) for name in SIDES}
        gains = {name: r['scores']['both']-r['scores']['exact'] for name, r in side.items()}
        gains['preceding_minus_following'] = gains['preceding']-gains['following']
        groups[group].append(gains)
        rows.append(dict(entry, context=context, side=side, gains=gains))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key in (*SIDES, 'preceding_minus_following'):
        data = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[key] for r in rs)) for g, rs in sorted(groups.items())]
        contrasts[key] = dict(groups=data, bootstrap=sampler(data, 1294000+index))
    result.update(scored=rows, contrasts=contrasts)
    return {k: r['bootstrap']['summary'] for k, r in contrasts.items()}


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_FLANK_SUPPORT'
    rows = [r['preceding_minus_following'] for r in summaries.values()]
    if all(r['mean'] > .01 and r['low'] > 0 for r in rows):
        return 'PRECEDING_ADVANTAGE'
    if all(r['mean'] < -.01 and r['high'] < 0 for r in rows):
        return 'FOLLOWING_ADVANTAGE'
    if all(r['low'] >= -.01 and r['high'] <= .01 for r in rows):
        return 'WITHIN_DIRECTION_MARGIN'
    return 'UNRESOLVED'


def run(audit, read, split, folds, budget):
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged, links = read(view)
        result, cases = prepare(frame, links, aged, split, folds, GEOMETRY[view], audit, budget)
        prepared[view] = result, cases, original, aged
    results = {view: row[0] for view, row in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, row) in enumerate(prepared.items()):
            summaries[view] = evaluate(*row, audit, i, budget)
    return dict(outcome=decide(summaries), results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1294_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    paths = {f'results/{study}/{phase}/{view}.json.gz' for study in ('E1193','E1198') for view in base.VIEWS}
    paths |= {f'results/E1190/{phase}/{view}_readiness.json.gz' for view in base.VIEWS}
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
        original, aged = [take(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1193','E1198')]
        geometry = take(f'results/E1190/{phase}/{view}_readiness.json.gz')['rows']
        return frame, original, aged, geometry

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, split, folds, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'preceding versus following line variant gain')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
        phase_receipt = mass.prior.receipt(result, audit, outputs, consumed, time.monotonic()-start)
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
