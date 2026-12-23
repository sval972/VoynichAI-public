"""Compare variant cues from two preceding manuscript lines."""

from collections import Counter, defaultdict
import hashlib
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1207 as copy, E1282 as identity, E1286 as prior, E1287 as inventory

base, archive, address, spaces = prior.base, prior.archive, prior.address, prior.spaces
OUT = 'results/E1289'
MODELS = ('near', 'far', 'base')
CONTRASTS = (('near', 'far'), ('near', 'base'), ('far', 'base'))


def geometry_key(row):
    prefix, _, number = row['locus'].rpartition('.')
    if prefix and number.isascii() and number.isdecimal():
        return row['page'], row['group'], row['fold'], prefix, int(number)
    return None


def links(lines, frame):
    multiplicity = Counter(geometry_key(row) for row in frame)
    indexed = {}
    for row in lines:
        key = geometry_key(row)
        if key is not None and multiplicity[key] == 1:
            indexed[key] = row
    for key, target in indexed.items():
        prefix, number = key[:-1], key[-1]
        near, far = (indexed.get((*prefix, number-lag)) for lag in (1, 2))
        if near is None or far is None:
            continue
        if target['source_index'] - near['source_index'] == near['source_index'] - far['source_index'] == 1:
            yield far, near, target


def different(a, b):
    x, y = Counter(a), Counter(b)
    return any(x[w]*len(b) != y[w]*len(a) for w in x.keys() | y.keys())


def prepare(frame, aged, audit, budget):
    lines, excluded = base.project(frame, audit)
    raw = {row['source_index']: row['line'] for row in frame}
    saved = {row['source_index']: row for row in aged['rows']}
    assert len(lines) == len(aged['rows']) == len(saved)
    words, bins = {}, {}
    for line in lines:
        budget()
        index = line['source_index']
        old = saved[index]
        assert all(old[k] == line[k] for k in identity.IDENTITY)
        events = line['events']
        digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
        assert digest == old['event_sha256'] and len(events) == old['events']
        tail, _ = copy.cut(events, audit)
        first = tuple(base.segment(raw[index].split(' ', 1)[0], audit))
        assert first[-1] == events[0][0][0] and len(tail) == old['supplied_tail_words']
        words[index] = [first, *tail]
        by_length = defaultdict(list)
        for word in words[index]:
            by_length[len(word)].append(word)
        bins[index] = by_length
    triples, cases, groups, distinct_groups = [], [], set(), set()
    counts = Counter()
    distinct = 0
    for far, near, target in links(lines, frame):
        budget()
        indices = [r['source_index'] for r in (far, near, target)]
        triples.append(indices)
        older, recent = bins[indices[0]], bins[indices[1]]
        line_words = words[indices[2]]
        ident = {k: target[k] for k in identity.IDENTITY}
        for i, word in enumerate(line_words[1:], 1):
            n = len(word)
            if n < 3:
                counts['TOO_SHORT'] += 1
            elif n not in older or n not in recent:
                counts['MISSING_LENGTH'] += 1
            else:
                counts['ELIGIBLE'] += 1
                groups.add(target['group'])
                unequal = different(recent[n], older[n])
                if unequal:
                    distinct += 1
                    distinct_groups.add(target['group'])
                entry = dict(ident, word_index=i, length=n, donor_lines=indices[:2],
                             donor_counts=[len(older[n]), len(recent[n])], different=unequal)
                cases.append((entry, word, line_words[i-1][-1], recent[n], older[n]))
    support = dict(lines=len(lines), triples=len(triples), cases=len(cases), groups=len(groups),
                   distinct=distinct, distinct_groups=len(distinct_groups), dispositions=dict(counts),
                   passes=len(cases) >= 100 and len(groups) >= 12
                   and distinct >= 60 and len(distinct_groups) >= 10)
    return dict(support=support, excluded=excluded, triples=triples,
                eligible=[entry for entry, *_ in cases]), cases


def score(target, donors, probability, audit):
    if audit:
        found = sum(inventory.distance(target, d) in (1, 2) for d in donors)
        expected = fsum(probability(d) for d in donors)
    else:
        counts = Counter(donors)
        found = sum(n for d, n in counts.items() if inventory.distance(target, d) in (1, 2))
        expected = fsum(n*probability(d) for d, n in counts.items())
    return dict(observed=found/len(donors), expected=expected/len(donors),
                gain=log2((len(donors)+found)/(len(donors)+expected)))


def evaluate(result, cases, original, aged, audit, index, budget):
    models = {f: spaces.frozen_models(original['folds'][str(f)], aged['fits'][str(f)], audit) for f in range(5)}
    fitting = {f: set(original['folds'][str(f)]['groups']) for f in range(5)}
    rows, groups, kernels, cache = [], defaultdict(list), {}, {}
    recurrence = prior.backward if audit else prior.forward
    for entry, target, context, near, far in cases:
        budget()
        fold, group, n = entry['fold'], entry['group'], entry['length']
        assert group not in fitting[fold]
        if (fold, n) not in kernels:
            kernels[fold, n] = tuple(prior.factors(models[fold], n, base.AGE_CAP))
        context_id = address.INDEX[context]

        def probability(donor):
            key = fold, context_id, donor
            if key not in cache:
                ids = tuple(address.INDEX[glyph] for glyph in donor)
                masses = recurrence(ids, context_id, kernels[fold, n])
                p = fsum(masses[1:])
                assert 0 < p < 1
                cache[key] = p
            return cache[key]

        diagnostics = {k: score(target, donors, probability, audit) for k, donors in (('near', near), ('far', far))}
        gains = {k: val['gain'] for k, val in diagnostics.items()}
        gains['base'] = 0.
        groups[group].append(gains)
        rows.append(dict(entry, target=list(target), context=context, diagnostics=diagnostics))
    contrasts = {}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    for a, b in CONTRASTS:
        data = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[a]-r[b] for r in rs))
                for g, rs in sorted(groups.items())]
        contrasts[a+'_'+b] = dict(groups=data, bootstrap=sampler(data, 1289000+index))
    result.update(scored=rows, contrasts=contrasts)
    return {key: row['bootstrap']['summary'] for key, row in contrasts.items()}


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_EARLIER_LINE_SUPPORT'

    def wins(s, a, b):
        if (a, b) in CONTRASTS:
            r = s[a+'_'+b]
            return r['mean'] > .01 and r['low'] > 0
        r = s[b+'_'+a]
        return r['mean'] < -.01 and r['high'] < 0

    for a in MODELS:
        if all(wins(s, a, b) for s in summaries.values() for b in MODELS if a != b):
            return a.upper()+'_EARLIER_LINE_ADVANTAGE'
    return 'UNRESOLVED'


def run(audit, read, budget):
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged = read(view)
        prepared[view] = (*prepare(frame, aged, audit, budget), original, aged)
    results = {v: value[0] for v, value in prepared.items()}
    summaries = {}
    if all(result['support']['passes'] for result in results.values()):
        for i, (view, value) in enumerate(prepared.items()):
            summaries[view] = evaluate(*value, audit, i, budget)
    return dict(outcome=decide(summaries), results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1289_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    paths = {f'results/{study}/{phase}/{view}.json.gz' for study in ('E1193','E1198') for view in base.VIEWS}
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
        return frame, original, aged

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'earlier line variant prediction')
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
