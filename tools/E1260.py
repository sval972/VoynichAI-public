"""Test start- and end-relative context at fixed whole-word edges."""

from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import fsum, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1258 as ordering

base, opened = ordering.base, ordering.opened
OUT = 'results/E1260'
NAMES = ('end_start', 'end_pooled', 'start_pooled')


def clocks(word, audit):
    """Yield the same symmetric interior window in both constructions."""
    n = len(word)
    if audit:
        positions = [(n-end, n-end+1, end) for end in reversed(range(3, 8))
                     if 3 <= n-end+1 <= 7]
    else:
        positions = [(i, i+1, n-i) for i in range(2, n-2) if i+1 <= 7 and n-i <= 7]
    return [(i, start, end, word[i-2:i], word[i]) for i, start, end in positions]


def features(word):
    rows = [(start, end, context, target) for _, start, end, context, target in clocks(word, False)
            if start != end]
    return tuple(tuple(sorted(Counter((row[i], row[2], row[3]) for row in rows).items()))
                 for i in (0, 1))


def fit(words, audit):
    pooled = ordering.fit(words, audit)
    if audit:
        all_rows, excluded = Counter(), [Counter() for _ in range(5)]
        for fold, word in words:
            events = [(label, age, context, target)
                      for _, start, end, context, target in clocks(word, True)
                      for label, age in (('start', start), ('end', end))]
            all_rows.update(events)
            excluded[fold].update(events)
        table = []
        for own in excluded:
            rows = defaultdict(Counter)
            for (label, age, context, target), n in (all_rows-own).items():
                rows[label, age, context][target] = n
            table.append(dict(rows))
    else:
        table = []
        for excluded_fold in range(5):
            rows = defaultdict(Counter)
            for own, word in words:
                if own == excluded_fold:
                    continue
                for _, start, end, context, target in clocks(word, False):
                    rows['start', start, context][target] += 1
                    rows['end', end, context][target] += 1
            table.append(dict(rows))
    for t in table:
        assert sum(sum(v.values()) for k, v in t.items() if k[0] == 'start') == sum(
            sum(v.values()) for k, v in t.items() if k[0] == 'end')
    return list(zip(pooled, table, strict=True))


def update(row, target, prior, audit):
    total = sum(row.values())+4
    return (Fraction(row.get(target, 0), total)+Fraction(4, total)*prior if audit
            else (row.get(target, 0)+4*prior)/total)


def word_weights(word, model, audit):
    pooled, table = model
    active = {i: (start, end) for i, start, end, _, _ in clocks(word, audit) if start != end}
    masses = []
    for i, target in enumerate(word[1:], 1):
        p = ordering.half_count(pooled, ('bigram', word[i-1]), target)
        context = word[i-2:i]
        if i > 1:
            p = update(pooled.get(('context', *context), {}), target, p, audit)
        if i in active:
            start, end = active[i]
            s = update(table.get(('start', start, context), {}), target, p, audit)
            e = update(table.get(('end', end, context), {}), target, p, audit)
        else:
            s = e = p
        masses.append((p, s, e))
    return tuple(prod(vector) for vector in zip(*masses))


def normalize(candidates, model, audit):
    result = []
    for values in zip(*(word_weights(word, model, audit) for word in candidates)):
        total = sum(values)
        probabilities = [p/total for p in values]
        assert sum(probabilities) == 1 and all(p > 0 for p in probabilities)
        result.append(probabilities)
    return result


def prepare(saved, budget):
    words, cases, ledger = [], [], []
    groups, clock_groups, original_classes = set(), set(), set()
    seen, clock_words = set(), 0
    for record in saved['classes']:
        budget()
        variants = [tuple(w) for w in record['variants']]
        signature = (record['first'], record['last'], tuple(tuple(t) for t in record['transitions']))
        bins = defaultdict(list)
        for word in variants:
            assert ordering.exact.signature(word) == signature
            if record['status'] == 'VARIABLE':
                bins[word[1], word[-2]].append(word)
        addresses = {edge: len({features(w) for w in forms}) > 1 for edge, forms in bins.items()}
        for row in record['occurrences']:
            word, fold = tuple(row['word']), row['fold']
            identity = row['source_index'], row['position']
            assert identity not in seen and set(word) <= ordering.ALPHABET and fold in range(5)
            seen.add(identity)
            words.append((fold, word))
            if record['status'] != 'VARIABLE':
                continue
            edge = word[1], word[-2]
            candidates = tuple(bins[edge])
            assert word in candidates
            active = len(candidates) > 1
            clock = addresses[edge]
            entry = {k: row[k] for k in ('group', 'fold', 'source_index', 'position', 'locus')}
            entry.update(edge=list(edge), variants=len(candidates), clock_variable=clock,
                         disposition='VARIABLE' if active else 'FIXED_EDGE_SINGLETON')
            ledger.append(entry)
            if active:
                groups.add(row['group'])
                original_classes.add(signature)
                cases.append((entry, word, candidates))
                if clock:
                    clock_groups.add(row['group'])
                    clock_words += 1
    assert len(words) == saved['support']['eligible'] and len(ledger) == saved['support']['words']
    support = dict(fit_words=len(words), original_variable=len(ledger), fixed_edge_words=len(cases),
                   groups=len(groups), classes=len(original_classes), clock_words=clock_words,
                   clock_groups=len(clock_groups), passes=(len(cases) >= 30 and len(groups) >= 8
                   and len(original_classes) >= 12 and clock_words >= 15 and len(clock_groups) >= 6))
    return words, cases, dict(support=support, ledger=ledger)


def evaluate(words, cases, result, audit, budget, index):
    models = fit(words, audit)
    scored, cache, by_group = [], {}, defaultdict(list)
    for entry, word, candidates in cases:
        budget()
        fold = entry['fold']
        key = fold, candidates
        if key not in cache:
            cache[key] = normalize(candidates, models[fold], audit)
        i = candidates.index(word)
        p, s, e = (row[i] for row in cache[key])
        values = [ordering.bits(r) for r in (e/s, e/p, s/p)]
        assert abs(values[0]-values[1]+values[2]) < 1e-9
        by_group[entry['group']].append(values)
        scored.append(dict(entry, candidate=i, probabilities=[list(map(str, row)) for row in cache[key]],
                           gains=dict(zip(NAMES, values, strict=True))))
    groups = [dict(group=group, words=len(rows), sums={name: fsum(row[i] for row in rows)
              for i, name in enumerate(NAMES)}) for group, rows in sorted(by_group.items())]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {name: sampler([dict(gain_bits=g['sums'][name], glyphs=g['words']) for g in groups], 1260000+index)
                 for name in NAMES}
    result.update(scored=scored, groups=groups, contrasts=contrasts)
    return {name: r['summary'] for name, r in contrasts.items()}


def decision(summaries):
    if all(all(s[k]['mean'] > .02 and s[k]['low'] > 0 for k in ('end_start', 'end_pooled')) for s in summaries.values()):
        return 'END_INTERIOR_ORDERING_GAIN'
    if all(s['end_start']['mean'] < -.02 and s['end_start']['high'] < 0
           and s['start_pooled']['mean'] > .02 and s['start_pooled']['low'] > 0 for s in summaries.values()):
        return 'START_INTERIOR_ORDERING_GAIN'
    return 'UNRESOLVED'


def run(audit, read, budget):
    prepared = {view: prepare(read(view), budget) for view in base.VIEWS}
    summaries = {}
    results = {view: value[2] for view, value in prepared.items()}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, value) in enumerate(prepared.items()):
            summaries[view] = evaluate(*value, audit, budget, i)
    outcome = decision(summaries) if summaries else 'UNASSESSABLE_INTERIOR_CLOCK_SUPPORT'
    return dict(outcome=outcome, results=results, summaries=summaries)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1260_registration.json')
    assert not reg['sources'] and reg['passes_per_file'] == dict(producer=1, auditor=1)
    allowed = reg['archives'][phase]
    closure = base.load('data/metadata/E1255_exposure_and_closure.json')
    assert closure['result'] == 'UNRESOLVED_AUDIT_PASS' and closure['remaining'] == 0
    assert allowed == closure[phase]['outputs']
    assert set(allowed) == {f'results/E1255/{phase}/{view}.json.gz' for view in base.VIEWS}
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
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
        path = f'results/E1255/{phase}/{view}.json.gz'
        assert path in allowed and path not in consumed
        base.write(f'{OUT}/{phase}/{view}_source_started.json', dict(path=path, digest=allowed[path]))
        consumed.append(path)
        return json.loads(opened.archive.read_once(path, allowed[path]))

    try:
        result = run(audit, read, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'fixed-edge interior clocks')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                       summaries=result['summaries'],
                       support={view: r['support'] for view, r in result['results'].items()},
                       unattested={view: r['unattested'] for view, r in result['results'].items()}, outputs=outputs, sources_consumed=consumed,
                       seconds=time.monotonic()-start)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


def fixture_check():
    from tests.test_word_interior_clocks import fixture
    inputs = fixture()
    produced = run(False, lambda _: inputs, lambda: None)
    audited = run(True, lambda _: inputs, lambda: None)
    base.near(json.loads(json.dumps(produced)), audited, 'fixture')
    assert produced['summaries'] and all(r['support']['passes'] for r in produced['results'].values())
    print('Real entry point and invented producer/auditor JSON round trip passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main('--audit' in sys.argv)
