"""Compare penultimate-glyph carry across ordinary word spaces."""

from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.E1268 import archive, base

OUT = 'results/E1272'
MODELS = ('near', 'far', 'edge')
CONTRASTS = (('near', 'far'), ('near', 'edge'), ('far', 'edge'))
IDENTITY = ('source_index', 'locus', 'page', 'group', 'fold')
ALPHABET = base.UNITS


def prepare(frame, audit):
    rows, excluded, dropped = [], [], []
    for line in frame:
        ident = {key: line[key] for key in IDENTITY}
        if line['group'] in base.EXCLUDED_GROUPS:
            excluded.append(dict(ident, reason='EXTERNAL_A2_FIT_GROUP'))
            continue
        words = [base.segment(word, audit) for word in line['line'].split(' ')]
        if any(word is None for word in words):
            excluded.append(dict(ident, reason='UNSUPPORTED_UNIT_IN_LINE'))
            continue
        if len(words) < 3:
            excluded.append(dict(ident, reason='NO_THREE_WORD_WINDOW'))
        triples = zip(words, words[1:], words[2:]) if audit else (
            (words[i-2], words[i-1], words[i]) for i in range(2, len(words)))
        for index, (a, b, c) in enumerate(triples, 2):
            row = dict(ident, word_index=index)
            if len(a) < 2 or len(b) < 2:
                dropped.append(dict(row, reason='MISSING_PENULTIMATE', lengths=[len(a), len(b)]))
                continue
            ctx = [b[-1], min(len(b), 3), min(len(c), 3), index == len(words)-1]
            rows.append(dict(row, context=ctx, near=b[-2], far=a[-2], target=c[0]))
    return rows, dict(excluded_lines=excluded, excluded_targets=dropped)


def fit(rows, audit):
    events = [(r['fold'], tuple(r['context']), r['near'], r['far'], r['target']) for r in rows]
    complete = Counter(e[1:] for e in events)
    tables = []
    for fold in range(5):
        if audit:
            fit_counts = complete-Counter(e[1:] for e in events if e[0] == fold)
        else:
            fit_counts = Counter(e[1:] for e in events if e[0] != fold)
        total = Counter()
        pooled = defaultdict(Counter)
        features = {m: defaultdict(Counter) for m in MODELS[:2]}
        for (context, near, far, target), n in fit_counts.items():
            total[target] += n
            pooled[context][target] += n
            features['near'][context, near][target] += n
            features['far'][context, far][target] += n
        tables.append((total, pooled, features))
    return tables


def probabilities(context, values, table, audit):
    total, pooled, features = table
    n_total = total.total()
    u = [Fraction(2*total[g]+1, 2*n_total+len(ALPHABET)) for g in ALPHABET]
    p_counts = pooled.get(context, Counter())
    n = p_counts.total()
    if not n:
        return [0, 0], [u, u, u]
    regular = [(p_counts[g]+20*p)/(n+20) for g, p in zip(ALPHABET, u, strict=True)]

    def mixture(counts):
        c = counts.total()
        if audit:
            return [p+Fraction(1, 4)*(Fraction(counts[g], c)-p) for g, p in zip(ALPHABET, regular, strict=True)]
        return [(3*p+Fraction(counts[g], c))/4 for g, p in zip(ALPHABET, regular, strict=True)]

    edge = mixture(p_counts)
    counts = [features[model].get((context, value), Counter())
              for model, value in zip(MODELS[:2], values, strict=True)]
    vectors = [mixture(c) if c else edge for c in counts]+[edge]
    assert all(sum(ps) == 1 and min(ps) > 0 for ps in vectors)
    return [c.total() for c in counts], vectors


def certify_marginal(table):
    _, pooled, features = table
    for model, cells in features.items():
        marginals = defaultdict(lambda: [Fraction(0)]*len(ALPHABET))
        for (context, value), counts in cells.items():
            idx = MODELS.index(model)
            values = (value, value)
            _, vectors = probabilities(context, values, table, True)
            for i, p in enumerate(vectors[idx]):
                marginals[context][i] += counts.total()*p
        assert marginals.keys() == pooled.keys()
        for context, counts in pooled.items():
            _, vectors = probabilities(context, (None, None), table, True)
            assert [p/counts.total() for p in marginals[context]] == vectors[2]


def assess(frame, audit, budget):
    rows, result = prepare(frame, audit)
    models = fit(rows, audit)
    if audit:
        for table in models:
            certify_marginal(table)
            budget()
    cache, groups, varying_groups = {}, set(), set()
    supported = varying = 0
    for row in rows:
        budget()
        context, fold = tuple(row['context']), row['fold']
        key = (fold, context, row['near'], row['far'])
        if key not in cache:
            cache[key] = probabilities(context, key[2:], models[fold], audit)
        counts, vectors = cache[key]
        row['off_fold_feature_counts'] = counts
        if min(counts) >= 5:
            supported += 1
            groups.add(row['group'])
            if vectors[0] != vectors[1]:
                varying += 1
                varying_groups.add(row['group'])
    support = dict(targets=len(rows), groups=len({r['group'] for r in rows}), both_seen=supported,
                   both_seen_groups=len(groups), varying=varying, varying_groups=len(varying_groups),
                   passes=supported >= 400 and len(groups) >= 20 and varying >= 200 and len(varying_groups) >= 15)
    result.update(ledger=rows, support=support)
    return result, cache


def evaluate(result, cache, audit, index, budget):
    groups, scored = defaultdict(list), []
    for row in result['ledger']:
        budget()
        vectors = cache[row['fold'], tuple(row['context']), row['near'], row['far']][1]
        i = ALPHABET.index(row['target'])
        p = {model: vector[i] for model, vector in zip(MODELS, vectors, strict=True)}
        gains = {a+'_'+b: log2(float(p[a]/p[b])) for a, b in CONTRASTS}
        groups[row['group']].append(gains)
        scored.append(dict(source_index=row['source_index'], word_index=row['word_index'],
                           probabilities={k: str(v) for k, v in p.items()}, gains=gains))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    result['scored'] = scored
    result['contrasts'] = {}
    for a, b in CONTRASTS:
        key = a+'_'+b
        data = [dict(group=g, glyphs=len(rows), gain_bits=fsum(r[key] for r in rows))
                for g, rows in sorted(groups.items())]
        result['contrasts'][key] = sampler(data, 1272000+index)
    return {key: item['summary'] for key, item in result['contrasts'].items()}


def decision(summaries):
    def wins(s, a, b):
        if (a, b) in CONTRASTS:
            row = s[a+'_'+b]
            return row['mean'] > .01 and row['low'] > 0
        row = s[b+'_'+a]
        return row['mean'] < -.01 and row['high'] < 0

    for a in MODELS:
        if all(wins(s, a, b) for s in summaries.values() for b in MODELS if b != a):
            return a.upper()+'_CARRY_ADVANTAGE'
    return 'UNRESOLVED'


def run(audit, read, budget):
    prepared = {view: assess(read(view), audit, budget) for view in base.VIEWS}
    results = {view: value[0] for view, value in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, value) in enumerate(prepared.items()):
            summaries[view] = evaluate(*value, audit, i, budget)
    outcome = decision(summaries) if summaries else 'UNASSESSABLE_CARRY_SUPPORT'
    return dict(outcome=outcome, results=results, summaries=summaries)


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                support={v: r['support'] for v, r in result['results'].items()}, summaries=result['summaries'],
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1272_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    allowed = reg['sources']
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

    def read(view):
        path = f'results/E1165/v1/{view}/frame.json.gz'
        assert path in allowed and path not in consumed
        base.write(f'{OUT}/{phase}/{view}_source_started.json', dict(path=path, digest=allowed[path]))
        consumed.append(path)
        rows = json.loads(archive.read_once(path, allowed[path]))
        base.validate_frame(rows, split, folds, base.ALPHABET)
        return rows

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'penultimate carry')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2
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
