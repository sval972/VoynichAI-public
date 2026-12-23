"""Predict cross-line placement given a three-word one-edit path."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, permutations
from math import exp, fsum, log, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1788 as prior

base, page, edits, aligned = prior.base, prior.page, prior.edits, prior.aligned
encode, SOURCE, MODES = prior.encode, prior.SOURCE, prior.MODES
OUT = 'results/E1789'
REG = 'data/metadata/E1789_registration.json'
PROTOCOL = 'experiments/E1789_EDIT_PATH_PLACEMENT_PROTOCOL.md'
CODE = 'tools/E1789.py'


def path_triples(rows, audit):
    graph = [set() for _ in rows]
    for i, j in combinations(range(len(rows)), 2):
        a, b = rows[i][1], rows[j][1]
        if a != b and edits.model.adjacent(a, b):
            graph[i].add(j)
            graph[j].add(i)
    if audit:
        for i, j, k in combinations(range(len(rows)), 3):
            a, b, c = j in graph[i], k in graph[i], k in graph[j]
            if a+b+c == 2 and rows[i][1] != rows[j][1] != rows[k][1] and rows[i][1] != rows[k][1]:
                yield (i, j, k), 0 if a and b else 1 if a and c else 2
        return
    wedges = {}
    for hub, neighbors in enumerate(graph):
        for i, j in combinations(sorted(neighbors), 2):
            if j not in graph[i] and rows[i][1] != rows[j][1]:
                ranks = tuple(sorted((i, j, hub)))
                assert ranks not in wedges
                wedges[ranks] = ranks.index(hub)
    yield from sorted(wedges.items())


def extract(lines, mode, audit, budget):
    pages = defaultdict(list)
    for locus, row in lines.items():
        pages[row['page']].append((locus, row))
    fit, cases = [], []
    for p, locations in sorted(pages.items()):
        budget()
        locations.sort(key=lambda pair: pair[1]['role']['source_line_start'])
        assert len({r['role']['source_line_start'] for _, r in locations}) == len(locations)
        assert len({(r['fold'], r['group']) for _, r in locations}) == 1
        fold, group = (locations[0][1][k] for k in ('fold', 'group'))
        cells = defaultdict(list)
        for rank, (locus, row) in enumerate(locations):
            literal = row['tokens']
            forms = literal if mode == 'EVA' else row['units']
            n = len(forms)
            layout = min(n, 20)//4, 3*rank//len(locations)
            for i in range(1, n):
                kind = bool(prior.prior.matched.whole.typed(literal[i], audit))
                role = 'SECOND' if i == 1 else 'LAST' if i == n-1 else 'INTERIOR'
                cell = i, role, kind
                word = tuple(forms[i])
                fit.append((fold, cell, layout, word))
                cells[cell].append((rank, word, layout, locus))
        for cell, rows in sorted(cells.items()):
            for indices, hub in path_triples(rows, audit):
                selected = [rows[j] for j in indices]
                ranks, words, slots, loci = zip(*selected, strict=True)
                x, y, z = ranks
                feature = (-1/(z-y), -1/(z-x), -1/(y-x))
                cases.append((fold, group, p, cell, loci, words, slots, feature, hub))
    return fit, cases


def fit_tables(records, held):
    lengths, short, detailed = (defaultdict(Counter) for _ in range(3))
    words, word_short, word_detailed = (defaultdict(Counter) for _ in range(3))
    vocab = defaultdict(set)
    for fold, cell, (width, third), w in records:
        if fold == held:
            continue
        n = len(w)
        vocab[n].add(w)
        lengths[cell][n] += 1
        short[cell, width][n] += 1
        detailed[cell, width, third][n] += 1
        words[cell, n][w] += 1
        word_short[cell, n, width][w] += 1
        word_detailed[cell, n, width, third][w] += 1
    return lengths, short, detailed, words, word_short, word_detailed, vocab


def position_probability(tables, cell, slot, word):
    lengths, short, detail, words, word_short, word_detail, vocab = tables
    width, third = slot
    n = len(word)
    p, q = 1/(len(vocab)+1), 1/(len(vocab.get(n, ()))+1)
    for table, key, mass in ((lengths, cell, 8), (short, (cell, width), 16),
                             (detail, (cell, width, third), 32)):
        counts = table.get(key)
        if counts:
            p = (counts[n]+mass*p)/(counts.total()+mass)
    for table, key, mass in ((words, (cell, n), 8), (word_short, (cell, n, width), 16),
                             (word_detail, (cell, n, width, third), 32)):
        counts = table.get(key)
        if counts:
            q = (counts[word]+mass*q)/(counts.total()+mass)
    return p*q


def weights(case, tables, audit):
    _, _, _, cell, _, words, slots, _, hub = case
    matrix = [[position_probability(tables, cell, s, w) for w in words] for s in slots]
    assignments = [0.]*3
    if audit:
        for order in permutations(range(3)):
            a, b, c = order
            assignments[order.index(hub)] += matrix[0][a]*matrix[1][b]*matrix[2][c]
    else:
        a, b = [j for j in range(3) if j != hub]
        for i in range(3):
            j, k = [v for v in range(3) if v != i]
            assignments[i] = matrix[i][hub]*(matrix[j][a]*matrix[k][b]+matrix[j][b]*matrix[k][a])
    return tuple(map(log, assignments))


def distribution(weights, features, beta):
    scores = [a+beta*b for a, b in zip(weights, features, strict=True)]
    m = max(scores)
    e = [exp(a-m) for a in scores]
    total = fsum(e)
    return [a/total for a in e]


def estimate(rows, audit):
    def terms(beta):
        gradient, curvature = [], []
        for w, f, y in rows:
            q = distribution(w, f, beta)
            mu = fsum(p*x for p, x in zip(q, f, strict=True))
            gradient.append(f[y]-mu)
            curvature.append(fsum(p*(x-mu)**2 for p, x in zip(q, f, strict=True)))
        return fsum(gradient)-beta, 1+fsum(curvature)
    if terms(0.)[0] <= 0:
        return 0.
    lower, upper = 0., float(len(rows))
    x = 0.
    for _ in range(60):
        derivative, curvature = terms(x)
        if abs(derivative) < 1e-12:
            return x
        if derivative > 0:
            lower = x
        else:
            upper = x
        proposal = x+derivative/curvature
        x = proposal if audit and lower < proposal < upper else (lower+upper)/2
    return x


def fit_fold(records, cases, held, audit):
    tables = fit_tables(records, held)
    supplied = [weights(c, tables, audit) for c in cases]
    beta = estimate([(w, c[-2], c[-1]) for c, w in zip(cases, supplied, strict=True) if c[0] != held], audit)
    ledger = []
    for c, w in zip(cases, supplied, strict=True):
        fold, g, p, cell, loci, _, _, f, y = c
        if fold == held:
            b, d = distribution(w, f, 0.), distribution(w, f, beta)
            ledger.append(dict(group=g, page=p, cell=list(cell), loci=list(loci), hub=y,
                               features=list(f), probabilities=[b,d], scores=[-log2(3),log2(b[y]),log2(d[y])]))
    return ledger, beta


def summarize(ledger, audit):
    groups = defaultdict(list)
    for r in ledger:
        groups[r['group']].append(r)
    support = len(groups) >= 20 and len(ledger) >= 60
    contrasts = {}
    calibration = []
    if support:
        bootstrap = base.reference_bootstrap if audit else base.bootstrap
        for name, a, b in (('local_position', 2, 1), ('local_uniform', 2, 0), ('position_uniform', 1, 0)):
            means = {g:fsum(r['scores'][a]-r['scores'][b] for r in z)/len(z) for g, z in sorted(groups.items())}
            total = fsum(means.values())
            omit = [(total-x)/(len(means)-1) for x in means.values()]
            boot = bootstrap([dict(group=g, glyphs=1, gain_bits=x) for g, x in means.items()], 1789000)['summary']
            contrasts[name] = dict(mean=total/len(means), range=[boot['low'], boot['high']],
                                   deletion=[min(omit), max(omit)])
        for index in range(2):
            residuals = [fsum((r['hub']==1)-r['probabilities'][index][1] for r in z)/len(z)
                         for z in groups.values()]
            calibration.append(fsum(residuals)/len(residuals))
    def win(name):
        z = contrasts[name]
        return z['mean'] > .01 and z['range'][0] > 1e-10 and z['deletion'][0] > 1e-10
    return dict(cases=len(ledger), groups=len(groups), support=support, contrasts=contrasts,
                middle=sum(r['hub']==1 for r in ledger), calibration=calibration,
                winner=support and win('local_position') and win('local_uniform'), ledger=ledger)


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policies = edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for view, lines in entries.items():
        views[view] = {}
        for mode in MODES:
            records, cases = extract(lines, mode, audit, budget)
            rows, fits = [], {}
            for held in sorted({r['fold'] for r in lines.values()}):
                budget()
                z, beta = fit_fold(records, cases, held, audit)
                rows.extend(z)
                fits[str(held)] = beta
                checkpoint(dict(view=view, mode=mode, fold=held, cases=len(z)))
            assert len(rows) == len(cases)
            views[view][mode] = summarize(rows, audit) | dict(fits=fits)
    panels = [r for view in views.values() for r in view.values()]
    status = 'UNASSESSABLE'
    if all(r['support'] for r in panels):
        status = 'LOCAL_PATH_PLACEMENT_FAVORED' if all(r['winner'] for r in panels) else 'UNRESOLVED'
    return dict(outcome=status, decision=dict(status=status), views=views, source_policy_counts=policies)


def qualify():
    rows = [(i, tuple(w), None, str(i)) for i, w in enumerate(('aaa', 'aab', 'abb', 'aaa'))]
    expected = [((0,1,2), 1), ((1,2,3), 0)]
    assert list(path_triples(rows, False)) == list(path_triples(rows, True)) == expected
    f = (-1., -.5, -1.)
    directional = [((0.,0.,0.), f, 1)]*60
    reversed_effect = [((0.,0.,0.), f, 0)]*60
    assert abs(estimate(directional, True)-estimate(directional, False)) < 1e-10
    assert estimate(directional, False) > 1
    assert estimate(reversed_effect, True) == estimate(reversed_effect, False) == 0
    assert abs(fsum(distribution((0.,0.,0.), f, 4.))-1) < 1e-12
    assert distribution((0.,0.,0.), f, 4.)[1] > 1/3
    words = (tuple('aaa'), tuple('aab'), tuple('abb'))
    cell, slots = (2, 'INTERIOR', False), ((1,0),(2,1),(3,2))
    case = (0, 'invented', 'page', cell, ('one','two','three'), words, slots, f, 1)
    records = [(1, cell, s, w) for s, w in zip(slots, words, strict=True)]*25
    held = [(0, cell, s, w) for s, w in zip(slots, reversed(words), strict=True)]*50
    tables = fit_tables(records+held, 0)
    assert tables == fit_tables(records, 0)
    x, y = weights(case, tables, False), weights(case, tables, True)
    assert all(abs(a-b)<1e-12 for a, b in zip(x,y,strict=True))
    assert distribution(x, f, 0.)[1] > 1/3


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
        for r, split, folds in prior.prior.bound.fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False, True):
        receipt = run_once(path, digest, split, folds, out, audit, '0'*40, True)
    assert receipt['status'] == 'AUDIT_PASS'
    result = base.readgz(out+'/producer.json.gz')
    assert all(len(panel['fits']) == 5 for view in result['views'].values() for panel in view.values())
    base.write(out+'/qualification.json', dict(status='PASS', native_payload_reads=0, complete=receipt,
               checks=['path graph and equal spelling rejection', 'paired ordering normalizer', 'fold exclusion',
                       'local and anti-local invented effects', 'independent optimizer', 'full invented audit']))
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
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split, folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)))


if __name__ == '__main__':
    main()
