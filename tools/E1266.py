"""Test cross-junction coupling with exact matched single-side marginals."""

from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import json
from math import fsum, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1264 as ordering

base, opened = ordering.base, ordering.opened
OUT = 'results/E1266'
V = len(base.UNITS)
MODELS = ('joint', 'product', 'uniform')
CONTRASTS = (('joint', 'product'), ('joint', 'uniform'), ('product', 'uniform'))


def junctions(words):
    return [(a[-1], b[0], a[-2], b[1]) for a, b in zip(words, words[1:])
            if len(a) > 1 and len(b) > 1]


def fit(lines, audit):
    events = [(row['fold'], junctions(row['words'])) for row in lines]
    total = Counter(item for _, rows in events for item in rows) if audit else None
    tables = []
    for fold in range(5):
        if audit:
            kept = total-Counter(item for own, rows in events if own == fold for item in rows)
        else:
            kept = Counter(item for own, rows in events if own != fold for item in rows)
        joint, left, right, sizes = Counter(), Counter(), Counter(), Counter()
        for (x, y, a, b), n in kept.items():
            joint[x, y, a, b] += n
            left[x, y, a] += n
            right[x, y, b] += n
            sizes[x, y] += n
        tables.append((joint, left, right, sizes))
    return tables


def factors(key, table, audit):
    x, y, a, b = key
    joint, left, right, sizes = table
    n, na, nb, N = joint[key], left[x, y, a], right[x, y, b], sizes[x, y]
    denominator = 2*N+V
    if audit:
        joint_p = (Fraction(n)+Fraction(1, 2*V))/(N+Fraction(V, 2))
        left_p = (na+Fraction(1, 2))/(N+Fraction(V, 2))
        right_p = (nb+Fraction(1, 2))/(N+Fraction(V, 2))
        assert left_p == Fraction(2*V*na+V, V*denominator)
        assert right_p == Fraction(2*V*nb+V, V*denominator)
        return joint_p, left_p*right_p
    return Fraction(2*V*n+1, V*denominator), Fraction((2*na+1)*(2*nb+1), denominator**2)


def weights(words, table, audit, cache):
    values = []
    for key in junctions(words):
        if key not in cache:
            cache[key] = factors(key, table, audit)
        values.append(cache[key])
    return tuple(prod(xs) for xs in zip(*values)) if values else (Fraction(1), Fraction(1))


def prepare(frame, audit, budget):
    lines, excluded = ordering.project(frame, audit)
    tables = fit(lines, audit)
    cache = [{} for _ in tables]
    groups, varying_groups = set(), set()
    ledger, cases = [], []
    mutable = varying = capped = 0
    for row in lines:
        budget()
        words, fold = row['words'], row['fold']
        size, forms = ordering.alternatives(words, audit)
        record = {k: row[k] for k in ('group', 'fold', 'source_index', 'page', 'locus')}
        record.update(words=len(words), alternatives=size)
        if not forms:
            capped += 1
            ledger.append(dict(record, status='OVER_CAP'))
            continue
        if size == 1:
            ledger.append(dict(record, status='SINGLETON'))
            continue
        mutable += 1
        groups.add(row['group'])
        products = [weights(form, tables[fold], audit, cache[fold]) for form in forms]
        assert len({len(junctions(form)) for form in forms}) == 1
        variation = len({joint/marginal for joint, marginal in products}) > 1
        if variation:
            varying += 1
            varying_groups.add(row['group'])
        raw = [[str(j), str(m)] for j, m in products]
        digest = hashlib.sha256(json.dumps([forms, raw], separators=(',', ':')).encode()).hexdigest()
        record.update(status='MUTABLE', interaction_varies=variation, observed_index=forms.index(words),
                      junctions=len(junctions(words)), candidate_sha256=digest)
        ledger.append(record)
        cases.append((record, products))
    support = dict(lines=len(lines), mutable=mutable, groups=len(groups), varying=varying,
                   varying_groups=len(varying_groups), over_cap=capped,
                   passes=mutable >= 30 and len(groups) >= 8 and varying >= 15 and len(varying_groups) >= 6)
    return dict(support=support, ledger=ledger, excluded=excluded), cases


def evaluate(result, cases, audit, budget, index):
    rows, groups = [], defaultdict(list)
    for entry, products in cases:
        budget()
        i = entry['observed_index']
        z = [sum(v) for v in zip(*products)]
        a, b = [p/den for p, den in zip(products[i], z, strict=True)]
        scores = dict(zip(MODELS, (a, b, Fraction(1, len(products))), strict=True))
        gains = {a+'_'+b: ordering.bits(scores[a]/scores[b]) for a, b in CONTRASTS}
        groups[entry['group']].append(gains)
        rows.append(dict(entry, probabilities={k: str(v) for k, v in scores.items()}, gains=gains,
                         normalizers=[str(v) for v in z]))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {a+'_'+b: sampler([dict(glyphs=len(rs), gain_bits=fsum(row[a+'_'+b] for row in rs))
                                    for _, rs in sorted(groups.items())], 1266000+index) for a, b in CONTRASTS}
    result.update(scored=rows, contrasts=contrasts)
    return {name: value['summary'] for name, value in contrasts.items()}


def decision(summaries):
    def wins(s, a, b):
        if (a, b) in CONTRASTS:
            v = s[a+'_'+b]
            return v['mean'] > .05 and v['low'] > 0
        v = s[b+'_'+a]
        return v['mean'] < -.05 and v['high'] < 0
    for a in MODELS:
        if all(wins(s, a, b) for s in summaries.values() for b in MODELS if b != a):
            return a.upper()+'_JUNCTION_ORDER_GAIN'
    return 'UNRESOLVED'


def run(audit, read, budget):
    prepared = {view: prepare(read(view), audit, budget) for view in base.VIEWS}
    results = {view: value[0] for view, value in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, value) in enumerate(prepared.items()):
            summaries[view] = evaluate(*value, audit, budget, i)
    outcome = decision(summaries) if summaries else 'UNASSESSABLE_JUNCTION_SUPPORT'
    return dict(outcome=outcome, results=results, summaries=summaries)


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                support={v: r['support'] for v, r in result['results'].items()}, summaries=result['summaries'],
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1266_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    allowed = reg['sources']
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
        path = f'results/E1165/v1/{view}/frame.json.gz'
        assert path in allowed and path not in consumed
        base.write(f'{OUT}/{phase}/{view}_source_started.json', dict(path=path, digest=allowed[path]))
        consumed.append(path)
        rows = json.loads(opened.archive.read_once(path, allowed[path]))
        base.validate_frame(rows, split, folds, base.ALPHABET)
        return rows

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'fixed-junction interaction')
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


def fixture_check():
    from tests.test_junction_interaction import fixture
    inputs = fixture()
    produced = run(False, lambda _: inputs, lambda: None)
    audited = run(True, lambda _: inputs, lambda: None)
    base.near(json.loads(json.dumps(produced)), audited, 'fixture')
    p = receipt(produced, False, {'owned-producer': 'digest'}, ['owned'], 0.)
    a = receipt(audited, True, {'owned-auditor': 'digest'}, ['owned'], 0.)
    assert p['status'] == 'COMPLETE' and a['status'] == 'AUDIT_PASS'
    for key in ('outcome', 'support', 'summaries'):
        base.near(json.loads(json.dumps(p))[key], json.loads(json.dumps(a))[key], 'fixture receipt')
    assert produced['outcome'] == 'JOINT_JUNCTION_ORDER_GAIN', produced['outcome']
    print('Invented producer, auditor, exact scores and real receipt JSON round trip passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main('--audit' in sys.argv)
