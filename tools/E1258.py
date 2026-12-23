"""Rank exact word-transition alternatives with fixed context and edge laws."""

from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import fsum, log2, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1255 as exact

base, opened = exact.base, exact.opened
OUT = 'results/E1258'
ALPHABET = frozenset(base.UNITS)
NAMES = ('context_uniform', 'edge_uniform', 'context_edge')


def role(index, length):
    return 'LAST' if index == length-1 else 'PENULTIMATE' if index == length-2 else 'SECOND' if index == 1 else 'INTERIOR'


def fit(words, audit):
    if not audit:
        tables = []
        for fold in range(5):
            counts = defaultdict(Counter)
            for own, word in words:
                if own == fold:
                    continue
                for i, target in enumerate(word[1:], 1):
                    counts['bigram', word[i-1]][target] += 1
                    counts['edge', role(i, len(word))][target] += 1
                    if i >= 2:
                        counts['context', *word[i-2:i]][target] += 1
            tables.append(dict(counts))
        return tables
    whole = Counter()
    excluded = [Counter() for _ in range(5)]
    for fold, word in words:
        transitions = [(('bigram', a), b) for a, b in zip(word, word[1:])]
        transitions += [(('context', a, b), c) for a, b, c in zip(word, word[1:], word[2:])]
        transitions += [(('edge', role(i, len(word))), word[i]) for i in range(1, len(word))]
        whole.update(transitions)
        excluded[fold].update(transitions)
    tables = []
    for held in excluded:
        rows = defaultdict(Counter)
        for (key, glyph), n in (whole-held).items():
            rows[key][glyph] = n
        tables.append(dict(rows))
    return tables


def half_count(table, key, target):
    row = table.get(key, {})
    return Fraction(2*row.get(target, 0)+1, 2*sum(row.values())+len(ALPHABET))


def weight(word, table, audit):
    contexts, edges = [], []
    for i, target in enumerate(word[1:], 1):
        pair = ('bigram', word[i-1])
        base_mass = half_count(table, pair, target)
        row = table.get(('context', *word[i-2:i]), {}) if i >= 2 else {}
        observations = sum(row.values())
        if audit:
            denominator = observations+4
            conditional = Fraction(row.get(target, 0), denominator) + Fraction(4, denominator)*base_mass
        else:
            conditional = (row.get(target, 0)+4*base_mass)/(observations+4)
        contexts.append(conditional)
        edges.append(half_count(table, ('edge', role(i, len(word))), target))
    return prod(contexts), prod(edges)


def probabilities(forms, table, audit):
    by_form = [weight(word, table, audit) for word in forms]
    result = []
    for values in zip(*by_form):
        normalizer = sum(values)
        normalized = [w/normalizer for w in values]
        assert sum(normalized) == 1 and all(p > 0 for p in normalized)
        result.append(normalized)
    return result


def bits(value):
    return log2(value.numerator)-log2(value.denominator)


def evaluate(saved, audit, budget, index):
    records = saved['classes']
    words, groups = [], set()
    seen = set()
    for record in records:
        budget()
        for row in record['occurrences']:
            word = tuple(row['word'])
            identity = (row['source_index'], row['position'])
            assert identity not in seen and set(word) <= ALPHABET and row['fold'] in range(5)
            seen.add(identity)
            words.append((row['fold'], word))
            groups.add(row['group'])
    support = saved['support']
    assert len(words) == support['eligible'] and len(groups) == support['all_groups']
    if not support['passes']:
        return dict(support=support, summaries={}, unattested={}, classes=[])
    tables = fit(words, audit)
    by_group, unseen_by_group = defaultdict(list), defaultdict(list)
    details = []
    for record in records:
        if record['status'] != 'VARIABLE':
            continue
        budget()
        forms = [tuple(w) for w in record['variants']]
        assert len(forms) > 1 and len(set(forms)) == len(forms)
        key = record['first'], record['last'], tuple(tuple(r) for r in record['transitions'])
        assert all(exact.signature(form) == key for form in forms)
        by_fold = {fold: probabilities(forms, tables[fold], audit) for fold in sorted({r['fold'] for r in record['occurrences']})}
        row_scores = []
        for row in record['occurrences']:
            fold = row['fold']
            candidate = forms.index(tuple(row['word']))
            p, q = (model[candidate] for model in by_fold[fold])
            values = bits(p*len(forms)), bits(q*len(forms)), bits(p/q)
            assert abs(values[0]-values[1]-values[2]) < 1e-9
            by_group[row['group']].append(values)
            counts = record['off_fold_counts'][fold]
            assert len(counts) == len(forms)
            unattested = not any(counts)
            if unattested:
                unseen_by_group[row['group']].append(values)
            row_scores.append(dict(source_index=row['source_index'], position=row['position'], locus=row['locus'],
                                   group=row['group'], fold=fold, candidate=candidate, unattested=unattested,
                                   gains=dict(zip(NAMES, values, strict=True))))
        details.append(dict(signature=[record['first'], record['last'], record['transitions']],
                            by_fold={str(f): [[str(p) for p in row] for row in ps] for f, ps in by_fold.items()},
                            occurrences=row_scores))
    assert len(details) == support['variable'] and len(by_group) == support['groups']
    assert sum(map(len, by_group.values())) == support['words']
    group_scores = [dict(group=group, words=len(rows),
                         gains={k: fsum(row[i] for row in rows) for i, k in enumerate(NAMES)})
                    for group, rows in sorted(by_group.items())]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {name: sampler([dict(gain_bits=g['gains'][name], glyphs=g['words']) for g in group_scores], 1258000+index)
                 for name in NAMES}
    unseen = dict(groups=len(unseen_by_group), words=sum(map(len, unseen_by_group.values())), means={})
    if unseen_by_group:
        unseen['means'] = {name: fsum(fsum(r[i] for r in rows)/len(rows)
                                       for rows in unseen_by_group.values())/len(unseen_by_group)
                           for i, name in enumerate(NAMES)}
    return dict(support=support, classes=details, groups=group_scores, contrasts=contrasts, unattested=unseen,
                summaries={name: r['summary'] for name, r in contrasts.items()})


def decision(results):
    if not all(r['support']['passes'] for r in results.values()):
        return 'UNASSESSABLE_WORD_CLASS_ORDERING'
    summaries = [r['summaries'] for r in results.values()]
    if all(all(s[k]['mean'] > .02 and s[k]['low'] > 0 for k in ('context_uniform', 'context_edge')) for s in summaries):
        return 'CONTEXT_ORDERING_GAIN'
    if all(s['edge_uniform']['mean'] > .02 and s['edge_uniform']['low'] > 0
           and s['context_edge']['mean'] < -.02 and s['context_edge']['high'] < 0 for s in summaries):
        return 'EDGE_ORDERING_GAIN'
    return 'UNRESOLVED'


def run(audit, read, budget):
    saved = {view: read(view) for view in base.VIEWS}
    if not all(r['support']['passes'] for r in saved.values()):
        results = {view: dict(support=r['support'], summaries={}, unattested={}) for view, r in saved.items()}
    else:
        results = {view: evaluate(r, audit, budget, i) for i, (view, r) in enumerate(saved.items())}
    return dict(outcome=decision(results), results=results)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1258_registration.json')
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
            base.near(result, base.readgz(producer_path), 'word class ordering')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                       summaries={view: r['summaries'] for view, r in result['results'].items()},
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
    from tests.test_word_class_ordering import fixture
    inputs = fixture()
    produced = run(False, lambda _: inputs, lambda: None)
    audited = run(True, lambda _: inputs, lambda: None)
    base.near(json.loads(json.dumps(produced)), audited, 'fixture')
    assert all(r['summaries']['context_uniform']['mean'] > 0 for r in produced['results'].values())
    print('Real entry point and invented producer/auditor JSON round trip passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main('--audit' in sys.argv)
