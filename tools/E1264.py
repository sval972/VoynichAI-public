"""Rank complete line orders while holding the word inventory and junctions fixed."""

from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
from itertools import product
import json
from math import fsum, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1255 as classes
from tools.E1258 import bits

base, opened = classes.base, classes.opened
OUT = 'results/E1264'
CAP = 4_096
MODELS = ('directed', 'undirected', 'uniform')
CONTRASTS = (('directed', 'undirected'), ('directed', 'uniform'), ('undirected', 'uniform'))


def slot(word):
    return word[0], word[-1], len(word)


def alternatives(words, audit):
    buckets = defaultdict(list)
    for i in range(1, len(words)-1):
        buckets[slot(words[i])].append(i)
    counter = {key: Counter(words[i] for i in indices) for key, indices in buckets.items()}
    size = classes.order_bound(counter)
    if size > CAP:
        return size, []
    forms = []
    path = list(words)
    if audit:
        bins = list(buckets)
        arrangements = [classes.queue_orders(counter[key], len(buckets[key])) for key in bins]
        for assignment in product(*arrangements):
            for key, values in zip(bins, assignment, strict=True):
                for i, word in zip(buckets[key], values, strict=True):
                    path[i] = word
            forms.append(tuple(path))
    else:
        def place(i):
            if i == len(words)-1:
                forms.append(tuple(path))
                return
            options = counter[slot(words[i])]
            for word, n in options.items():
                if n:
                    options[word] -= 1
                    path[i] = word
                    place(i+1)
                    options[word] += 1
        place(1)
    assert len(forms) == len(set(forms)) == size and words in forms
    original = Counter(words)
    fixed = [slot(w) for w in words]
    assert all(Counter(form) == original and [slot(w) for w in form] == fixed
               and (form[0], form[-1]) == (words[0], words[-1]) for form in forms)
    return size, sorted(forms)


def project(frame, audit):
    admitted, exclusions = base.project(frame, audit)
    sources = {r['source_index']: r for r in frame}
    lines = []
    for row in admitted:
        words = tuple(tuple(base.segment(w, audit)) for w in sources[row['source_index']]['line'].split(' '))
        assert list(base.events(words, audit)) == row['events']
        lines.append(dict({k: row[k] for k in ('group', 'fold', 'source_index', 'page', 'locus')}, words=words))
    return lines, exclusions


def training(lines, audit):
    edges = [(r['fold'], list(zip(r['words'], r['words'][1:]))) for r in lines]
    if audit:
        total = Counter(edge for _, pairs in edges for edge in pairs)
        return [total-Counter(edge for own, pairs in edges if own == fold for edge in pairs) for fold in range(5)]
    return [Counter(edge for own, pairs in edges if own != fold for edge in pairs) for fold in range(5)]


def pair_products(sequence, table, audit):
    if audit:
        weights = [(Fraction(2 if table[a, b] else 1),
                    Fraction(2+int(table[a, b] > 0)+int(table[b, a] > 0), 2))
                   for a, b in zip(sequence, sequence[1:])]
        return tuple(prod(values) for values in zip(*weights))
    directed = undirected = Fraction(1)
    for a, b in zip(sequence, sequence[1:]):
        forward, backward = table[a, b] > 0, table[b, a] > 0
        directed *= 1+forward
        undirected *= 1+Fraction(forward+backward, 2)
    return directed, undirected


def prepare(frame, audit, budget):
    lines, excluded = project(frame, audit)
    tables = training(lines, audit)
    records, candidates = [], []
    groups, varying_groups = set(), set()
    mutable = varying = over_cap = 0
    for row in lines:
        budget()
        words = row['words']
        size, forms = alternatives(words, audit)
        entry = {k: row[k] for k in ('group', 'fold', 'source_index', 'page', 'locus')}
        entry.update(words=len(words), candidates=size)
        if not forms:
            over_cap += 1
            records.append(dict(entry, status='OVER_CAP'))
            continue
        if size == 1:
            records.append(dict(entry, status='SINGLETON'))
            continue
        mutable += 1
        groups.add(row['group'])
        products = [pair_products(line, tables[row['fold']], audit) for line in forms]
        variable = any(len(set(values)) > 1 for values in zip(*products))
        if variable:
            varying += 1
            varying_groups.add(row['group'])
        proof = [[str(a), str(b)] for a, b in products]
        digest = hashlib.sha256(json.dumps([forms, proof], separators=(',', ':')).encode()).hexdigest()
        entry.update(status='MUTABLE', model_variation=variable, normalized_input_sha256=digest,
                     observed_index=forms.index(words))
        records.append(entry)
        candidates.append((entry, products))
    support = dict(lines=len(lines), mutable=mutable, groups=len(groups), varying=varying,
                   varying_groups=len(varying_groups), over_cap=over_cap,
                   passes=mutable >= 30 and len(groups) >= 8 and varying >= 15 and len(varying_groups) >= 6)
    return dict(support=support, ledger=records, exclusions=excluded), candidates


def evaluate(result, candidates, audit, budget, index):
    rows, groups = [], defaultdict(list)
    for entry, products in candidates:
        budget()
        i = entry['observed_index']
        normalizers = [sum(xs) for xs in zip(*products)]
        p, q = [raw/den for raw, den in zip(products[i], normalizers, strict=True)]
        scores = dict(zip(MODELS, (p, q, Fraction(1, len(products))), strict=True))
        gains = {a+'_'+b: bits(scores[a]/scores[b]) for a, b in CONTRASTS}
        groups[entry['group']].append(gains)
        rows.append(dict(entry, probabilities={k: str(v) for k, v in scores.items()}, gains=gains,
                         normalizers=[str(z) for z in normalizers]))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {a+'_'+b: sampler([dict(glyphs=len(rs), gain_bits=fsum(row[a+'_'+b] for row in rs))
                                    for _, rs in sorted(groups.items())], 1264000+index) for a, b in CONTRASTS}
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
            return a.upper()+'_LINE_ORDER_GAIN'
    return 'UNRESOLVED'


def run(audit, read, budget):
    prepared = {view: prepare(read(view), audit, budget) for view in base.VIEWS}
    results = {view: value[0] for view, value in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, value) in enumerate(prepared.items()):
            summaries[view] = evaluate(*value, audit, budget, i)
    outcome = decision(summaries) if summaries else 'UNASSESSABLE_LINE_ORDER_SUPPORT'
    return dict(outcome=outcome, results=results, summaries=summaries)


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                support={v: r['support'] for v, r in result['results'].items()}, summaries=result['summaries'],
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1264_registration.json')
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
            base.near(result, base.readgz(producer_path), 'fixed-inventory line order')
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
    from tests.test_line_inventory_order import fixture
    inputs = fixture()
    produced = run(False, lambda _: inputs, lambda: None)
    audited = run(True, lambda _: inputs, lambda: None)
    base.near(json.loads(json.dumps(produced)), audited, 'fixture')
    p = receipt(produced, False, {'owned-producer': 'digest'}, ['owned'], 0.)
    a = receipt(audited, True, {'owned-auditor': 'digest'}, ['owned'], 0.)
    assert p['status'] == 'COMPLETE' and a['status'] == 'AUDIT_PASS'
    for key in ('outcome', 'support', 'summaries'):
        base.near(json.loads(json.dumps(p))[key], json.loads(json.dumps(a))[key], 'fixture receipt')
    assert produced['outcome'] == 'DIRECTED_LINE_ORDER_GAIN', produced['outcome']
    print('Invented producer, auditor, exact scores and real receipt JSON round trip passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main('--audit' in sys.argv)
