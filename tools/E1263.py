"""Check reversal symmetry and score directional backoff at fixed edges."""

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
OUT = 'results/E1263'
MODELS = ('left', 'right', 'symmetric')
CONTRASTS = (('left', 'right'), ('left', 'symmetric'), ('right', 'symmetric'))


def normalize(values):
    total = sum(values)
    normalized = [value/total for value in values]
    assert min(normalized) > 0 and sum(normalized) == 1
    return normalized


def score_products(word, table, audit):
    numerators, full = [[], []], [[], []]
    for a, b, target in zip(word, word[1:], word[2:]):
        row = table.get(('context', a, b), {})
        prior = ordering.half_count(table, ('bigram', b), target)
        n = row.get(target, 0)
        denominator = sum(row.values())+4
        for i, extra in enumerate((4*prior, Fraction(4, len(ordering.ALPHABET)))):
            numerators[i].append(n+extra)
            full[i].append(Fraction(n, denominator)+extra/denominator if audit else (n+extra)/denominator)
    initial = ordering.half_count(table, ('bigram', word[0]), word[1])
    return tuple(prod(xs) for xs in numerators), tuple(initial*prod(xs) for xs in full)


def probabilities(forms, model, audit):
    results = []
    for reverse, table in enumerate(model):
        oriented = [w[::-1] if reverse else w for w in forms]
        first = oriented[0]
        expected = Counter(zip(first, first[1:]))
        expected[first[-2:]] -= 1
        expected += Counter()
        assert all(w[:2] == first[:2] and w[-2:] == first[-2:]
                   and Counter(zip(w[:-2], w[1:-1])) == expected for w in oriented)
        products = [score_products(w, table, audit) for w in oriented]
        numerator_vectors = [normalize(values) for values in zip(*(n for n, _ in products))]
        full_vectors = [normalize(values) for values in zip(*(f for _, f in products))]
        assert numerator_vectors == full_vectors
        results.append(full_vectors if audit else numerator_vectors)
    (left, symmetric_left), (right, symmetric_right) = results
    assert symmetric_left == symmetric_right
    return left, right, symmetric_left


def prepare(saved, budget):
    all_words, cases, ledger = [], [], []
    groups, seen = set(), set()
    classes = 0
    for record in saved['classes']:
        budget()
        active = False
        bins = defaultdict(list)
        if record['status'] == 'VARIABLE':
            key = record['first'], record['last'], tuple(tuple(r) for r in record['transitions'])
            for w in map(tuple, record['variants']):
                assert ordering.exact.signature(w) == key
                bins[w[1], w[-2]].append(w)
        for row in record['occurrences']:
            identity = row['source_index'], row['position']
            word, fold = tuple(row['word']), row['fold']
            assert identity not in seen and fold in range(5) and set(word) <= ordering.ALPHABET
            seen.add(identity)
            all_words.append((fold, word))
            if not bins:
                continue
            choices = tuple(bins[word[1], word[-2]])
            assert word in choices
            entry = {k: row[k] for k in ('source_index', 'position', 'locus', 'group', 'fold')}
            entry['alternatives'] = len(choices)
            ledger.append(entry)
            if len(choices) > 1:
                cases.append((entry, word, choices))
                groups.add(row['group'])
                active = True
        classes += active
    assert len(all_words) == saved['support']['eligible'] and len(ledger) == saved['support']['words']
    support = dict(fit_words=len(all_words), original_variable=len(ledger), fixed_edge_words=len(cases),
                   groups=len(groups), classes=classes, passes=len(cases) >= 30 and len(groups) >= 8 and classes >= 12)
    return all_words, cases, dict(support=support, ledger=ledger)


def evaluate(words, cases, result, audit, budget, index):
    direct = ordering.fit(words, audit)
    reflected = ordering.fit([(fold, word[::-1]) for fold, word in words], audit)
    models = list(zip(direct, reflected, strict=True))
    rows, groups, cache = [], defaultdict(list), {}
    distances = []
    for entry, word, forms in cases:
        budget()
        fold = entry['fold']
        key = fold, forms
        if key not in cache:
            cache[key] = probabilities(forms, models[fold], audit)
        left, right, symmetric = cache[key]
        i = forms.index(word)
        masses = dict(zip(MODELS, (left[i], right[i], symmetric[i]), strict=True))
        gains = {a+'_'+b: ordering.bits(masses[a]/masses[b]) for a, b in CONTRASTS}
        distance = sum(abs(p-q) for p, q in zip(left, right))/2
        distances.append(distance)
        groups[entry['group']].append(gains)
        rows.append(dict(entry, candidate=i, exact_symmetric_equal=True,
                         probabilities=[list(map(str, model)) for model in cache[key]],
                         total_variation=str(distance), gains=gains))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {a+'_'+b: sampler([dict(glyphs=len(rs), gain_bits=fsum(row[a+'_'+b] for row in rs))
                                    for _, rs in sorted(groups.items())], 1263000+index) for a, b in CONTRASTS}
    result.update(scored=rows, contrasts=contrasts, diagnostics=dict(symmetric_equal=len(rows),
                   directional_distinct=sum(d > 0 for d in distances),
                   max_total_variation=dict(exact=str(max(distances)), decimal=float(max(distances)))))
    return {name: r['summary'] for name, r in contrasts.items()}


def decision(summaries):
    def wins(s, a, b):
        if (a, b) in CONTRASTS:
            value = s[a+'_'+b]
            return value['mean'] > .02 and value['low'] > 0
        value = s[b+'_'+a]
        return value['mean'] < -.02 and value['high'] < 0
    for a in MODELS:
        if all(wins(s, a, b) for s in summaries.values() for b in MODELS if b != a):
            return a.upper()+'_DIRECTION_LAW_GAIN'
    return 'UNRESOLVED'


def run(audit, read, budget):
    prepared = {view: prepare(read(view), budget) for view in base.VIEWS}
    results = {view: value[2] for view, value in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, values) in enumerate(prepared.items()):
            summaries[view] = evaluate(*values, audit, budget, i)
    outcome = decision(summaries) if summaries else 'UNASSESSABLE_DIRECTION_SUPPORT'
    return dict(outcome=outcome, results=results, summaries=summaries)


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                support={v: r['support'] for v, r in result['results'].items()}, summaries=result['summaries'],
                diagnostics={v: r.get('diagnostics') for v, r in result['results'].items()},
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1263_registration.json')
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
            base.near(result, base.readgz(producer_path), 'fixed-edge reversal')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2
        phase_receipt = receipt(result, audit, outputs, consumed, time.monotonic()-start)
        if audit:
            keys = ('outcome', 'support', 'summaries', 'diagnostics')
            base.near({k: phase_receipt[k] for k in keys}, {k: producer[k] for k in keys}, 'receipt')
        base.write(f'{OUT}/{phase}_complete.json', phase_receipt)
        print(json.dumps(phase_receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


def fixture_check():
    from tests.test_word_direction_symmetry import fixture
    inputs = fixture()
    produced = run(False, lambda _: inputs, lambda: None)
    audited = run(True, lambda _: inputs, lambda: None)
    base.near(json.loads(json.dumps(produced)), audited, 'fixture')
    p = receipt(produced, False, {'owned-producer': 'digest'}, ['owned'], 0.)
    a = receipt(audited, True, {'owned-auditor': 'digest'}, ['owned'], 0.)
    assert p['status'] == 'COMPLETE' and a['status'] == 'AUDIT_PASS'
    for key in ('outcome', 'support', 'summaries', 'diagnostics'):
        base.near(json.loads(json.dumps(p))[key], json.loads(json.dumps(a))[key], 'fixture receipt')
    assert all(r['passes'] for r in p['support'].values()) and p['summaries']
    print('Invented producer, auditor, exact scores and real receipt JSON round trip passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main('--audit' in sys.argv)
