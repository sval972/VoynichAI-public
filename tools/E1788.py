"""Held direction prediction for adjacent one-sign substitutions."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import exp, log, log1p
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1787 as prior

base, page, edits, aligned = prior.base, prior.page, prior.edits, prior.aligned
encode, SOURCE, MODES = prior.encode, prior.SOURCE, prior.MODES
OUT = 'results/E1788'
REG = 'data/metadata/E1788_registration.json'
PROTOCOL = 'experiments/E1788_SUBSTITUTION_ORIENTATION_PROTOCOL.md'
CODE = 'tools/E1788.py'
LOG2 = log(2)


def sigmoid(x):
    return 1 / (1 + exp(-x))


def score(x, observed, audit):
    if audit:
        return log(sigmoid(x if observed else -x), 2)
    return -log1p(exp(-x if observed else x)) / LOG2


def slot(i, n):
    return 8 * i // n, min(i, 8), min(n-1-i, 8)


def sign_changes(a, b, audit):
    if len(a) != len(b):
        return None
    indices = [i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y]
    if audit:
        eligible = [(i, a[i], b[i]) for i in range(len(a))
                    if a[i] != b[i] and a[:i] == b[:i] and a[i+1:] == b[i+1:]]
        assert len(eligible) <= 1
        return eligible[0] if eligible else None
    if len(indices) == 1:
        j = indices[0]
        return j, a[j], b[j]
    return None


def extract(entries, mode, audit, budget):
    tokens, pairs = [], []
    for locus, r in sorted(entries.items()):
        budget()
        words = r['tokens']
        forms = list(map(tuple, words if mode == 'EVA' else r['units']))
        kinds = [bool(prior.matched.whole.typed(word, audit)) for word in words]
        n = len(forms)
        for i in range(2, n-1):
            tokens.append((r['fold'], forms[i], kinds[i], slot(i, n)))
        for i in range(2, n-2):
            if kinds[i] != kinds[i+1]:
                continue
            a, b = forms[i:i+2]
            change = sign_changes(a, b, audit)
            if change is None:
                continue
            j, left, right = change
            lo, hi = sorted((left, right))
            shape = (kinds[i], len(a), j, a[:j]+a[j+1:])
            identity = (locus, i, r['group'], r['fold'])
            pairs.append((identity, shape, lo, hi, slot(i, n), slot(i+1, n), left == lo))
    return tokens, pairs


def slot_counts(tokens, held):
    broad, shapes, relative, exact = (defaultdict(Counter) for _ in range(4))
    alphabet = set()
    for fold, word, kind, pos in tokens:
        if fold == held:
            continue
        alphabet.update(word)
        for j, glyph in enumerate(word):
            key = kind, len(word), j
            shape = (*key, word[:j]+word[j+1:])
            broad[key][glyph] += 1
            shapes[shape][glyph] += 1
            relative[shape, pos[0]][glyph] += 1
            exact[shape, pos][glyph] += 1
    return broad, shapes, relative, exact, len(alphabet)+1


def offset_probability(tables, shape, pos, sign):
    broad, shapes, relative, exact, vocabulary = tables
    p = 1 / vocabulary
    levels = (broad.get(shape[:3]), shapes.get(shape),
              relative.get((shape, pos[0])), exact.get((shape, pos)))
    for counter, concentration in zip(levels, (4, 8, 12, 16), strict=True):
        if counter:
            p = (counter[sign]+concentration*p) / (counter.total()+concentration)
    return p


def odds(pair, tables, audit):
    _, shape, lo, hi, first, second, _ = pair
    p = offset_probability(tables, shape, first, lo)
    q = offset_probability(tables, shape, first, hi)
    r = offset_probability(tables, shape, second, lo)
    s = offset_probability(tables, shape, second, hi)
    return log(p*s/(q*r)) if audit else log(p)+log(s)-log(q)-log(r)


def estimate(examples, audit):
    """Fixed N(0, 1/4) log-odds penalty, solved by two algorithms."""
    if audit:
        value = 0.
        for _ in range(64):
            p = [sigmoid(x+value) for x, _ in examples]
            gradient = sum(y-q for (_, y), q in zip(examples, p, strict=True))-4*value
            if abs(gradient) < 1e-11:
                return value
            value += gradient/(4+sum(q*(1-q) for q in p))
        raise ValueError('AUDITOR_OFFSET_CONVERGENCE')
    lower, upper = -len(examples)/4-1, len(examples)/4+1
    for _ in range(60):
        mid = (lower+upper)/2
        gradient = sum(y-sigmoid(x+mid) for x, y in examples)-4*mid
        if gradient > 0:
            lower = mid
        else:
            upper = mid
    return (lower+upper)/2


def run_fold(tokens, pairs, held, audit):
    tables = slot_counts(tokens, held)
    training, held_rows = defaultdict(list), []
    for pair in pairs:
        identity, _, lo, hi, _, _, observed = pair
        x = odds(pair, tables, audit)
        if identity[3] == held:
            held_rows.append((identity, lo, hi, observed, x))
        else:
            training[lo, hi].append((x, observed))
    weights = {k: estimate(v, audit) for k, v in sorted(training.items())}
    ledger = []
    for identity, lo, hi, y, x in held_rows:
        direction = weights.get((lo, hi), 0.)
        ledger.append(dict(identity=list(identity), signs=[lo, hi], observed=int(y),
                           fit=len(training.get((lo, hi), ())), baseline=sigmoid(x),
                           direction=sigmoid(x+direction), bits=[-1., score(x, y, audit),
                                                                 score(x+direction, y, audit)]))
    return ledger, [[*k, len(training[k]), weights[k]] for k in weights]


def summarize(ledger, audit, seed):
    by_group = defaultdict(list)
    for row in ledger:
        by_group[row['identity'][2]].append(row)
    n, n_covered = len(ledger), sum(row['fit'] >= 5 for row in ledger)
    support = len(by_group) >= 20 and n >= 100 and n_covered >= 50
    contrasts = {}
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    if support:
        for name, a, b in (('direction_position', 2, 1), ('direction_coin', 2, 0),
                            ('position_coin', 1, 0)):
            means = {g:sum(row['bits'][a]-row['bits'][b] for row in z)/len(z)
                     for g, z in sorted(by_group.items())}
            total = sum(means.values())
            interval = bootstrap([dict(group=g, glyphs=1, gain_bits=x)
                                  for g, x in means.items()], seed)['summary']
            omit = [(total-x)/(len(means)-1) for x in means.values()]
            contrasts[name] = dict(mean=total/len(means), interval=[interval['low'], interval['high']],
                                   deletion=[min(omit), max(omit)])
    calibration = {}
    for law in ('baseline', 'direction'):
        bins = defaultdict(list)
        for row in ledger:
            bins[min(3, int(4*row[law]))].append((row['observed'], row[law]))
        calibration[law] = [[k, len(z), sum(a for a, _ in z), sum(b for _, b in z)]
                            for k, z in sorted(bins.items())]
    def wins(name):
        z = contrasts[name]
        return z['mean'] > .01 and z['interval'][0] > 1e-10 and z['deletion'][0] > 1e-10
    winner = support and wins('direction_position') and wins('direction_coin')
    return dict(support=support, groups=len(by_group), pairs=n, covered=n_covered,
                winner=winner, contrasts=contrasts, calibration=calibration, ledger=ledger)


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policies = edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for v, lines in entries.items():
        views[v] = {}
        for mode in MODES:
            tokens, pairs = extract(lines, mode, audit, budget)
            rows, fits = [], {}
            for held in sorted({r['fold'] for r in lines.values()}):
                budget()
                z, w = run_fold(tokens, pairs, held, audit)
                rows.extend(z)
                fits[str(held)] = w
                checkpoint(dict(view=v, units=mode, fold=held, pairs=len(z), coefficients=len(w)))
            assert len(rows) == len(pairs)
            views[v][mode] = summarize(rows, audit, 1788000) | dict(fits=fits)
    panels = [r for view in views.values() for r in view.values()]
    status = 'UNASSESSABLE'
    if all(r['support'] for r in panels):
        status = 'DIRECTION_FAVORED' if all(r['winner'] for r in panels) else 'UNRESOLVED'
    return dict(outcome=status, decision=dict(status=status), views=views, source_policy_counts=policies)


def qualify():
    assert sign_changes(('a', 'b'), ('a', 'c'), False) == (1, 'b', 'c')
    assert sign_changes(('a', 'b'), ('a', 'c'), True) == (1, 'b', 'c')
    assert sign_changes(('a', 'b'), ('b', 'a'), True) is None
    assert sign_changes(('a',), ('a', 'a'), True) is None
    for data in ([(0., True)]*40, [(2., True), (-2., False)]*20, [(0., False)]*40):
        assert abs(estimate(data, False)-estimate(data, True)) < 1e-11
    assert estimate([(0., True)]*40, False) > 1
    assert abs(estimate([(2., True), (-2., False)]*20, False)) < 1e-11
    left, right = slot(2, 6), slot(3, 6)
    tokens = ([(1, ('a', 'b'), False, left), (1, ('a', 'c'), False, right)]*40
              + [(0, ('a', 'c'), False, left), (0, ('a', 'b'), False, right)]*60)
    pair = (('invented', 2, 'group0', 0), (False, 2, 1, ('a',)), 'b', 'c', left, right, False)
    t = slot_counts(tokens, 0)
    assert t == slot_counts(tokens[:80], 0)
    x = odds(pair, t, False)
    assert x > 1 and abs(x-odds(pair, t, True)) < 1e-12
    assert abs(2**score(x, True, False)+2**score(x, False, False)-1) < 1e-12


def run_once(path, digest, split, folds, out, audit, freeze, owned=False):
    phase = 'auditor' if audit else 'producer'
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f'{out}/{phase}_started.json', dict(freeze=freeze, owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        assert peak < 512*1024**2 and time.monotonic()-start < 180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 4*1024**2
            base.write(f'{out}/{phase}_source_journal.json', dict(path=path, sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path, digest, True), split, folds,
                              audit, budget, checkpoint, owned)
        budget()
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic()-start, peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',
                   dict(freeze=freeze, error_type=type(error).__name__, error=str(error),
                        consumed=consumed, remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json', dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path, 'xb') as f:
        for r, split, folds in prior.bound.fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False, True):
        receipt = run_once(path, digest, split, folds, out, audit, '0'*40, True)
    assert receipt['status'] == 'AUDIT_PASS'
    result = base.readgz(out+'/producer.json.gz')
    assert all(len(panel['fits']) == 5 for view in result['views'].values() for panel in view.values())
    base.write(out+'/qualification.json', dict(status='PASS', native_payload_reads=0, complete=receipt,
               checks=['exact substitution', 'independent swap normalizer', 'directional and positional controls',
                       'held fold exclusion', 'bisection and Newton agreement', 'full invented audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source'] == SOURCE and not (SOURCE.keys() & reg['bindings'].keys())
    assert all(base.sha(p) == h for p, h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status'] == 'PASS'
    assert len(freeze) == 40 and subprocess.check_output(
        ['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip() == freeze
    for path in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(['git', 'show', f'{freeze}:{path}'], cwd=ROOT)).hexdigest() == base.sha(path)
    split, folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)))


if __name__ == '__main__':
    main()
