"""Calculate four-line outer moment bounds for arbitrary disjoint copying."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1761 as learned, E1765 as four

aligned_scope, bound, matched = four.aligned_scope, four.bound, four.matched
base, page, edits, aligned, encode = four.base, four.page, four.edits, four.aligned, four.encode
relaxed = learned.relaxed
SOURCE = four.SOURCE
OUT = 'results/E1768'
REG = 'data/metadata/E1768_registration.json'
PROTOCOL = 'experiments/E1768_FOUR_LINE_COPY_CAPACITY_PROTOCOL.md'
CODE = 'tools/E1768.py'
NAMES = ('PAIR', 'TRIPLE', 'DOUBLE', 'ALL_FOUR')
MULTIPLICITIES = (6, 4, 3, 1)
MARGINS = (relaxed.PAIR_MARGIN, relaxed.TRIPLE_MARGIN, F(25, 100000), F(125, 1000000))
GUARD = F(1, 10**9)


def pair_projections(rows, sizes, audit):
    n, squares = sum(sizes), sum(x*x for x in sizes)
    hits = 0
    for i, j in combinations(range(len(rows)), 2):
        a, b = rows[i], rows[j]
        eq = sum(a[w]*b[w] for w in a.keys() & b.keys())
        if not eq:
            continue
        if audit:
            rest = [x for k, x in enumerate(sizes) if k not in (i, j)]
            outside = sum(x*y for x, y in combinations(rest, 2))
        else:
            s, t = sizes[i], sizes[j]
            outside = ((n-s-t)**2 - squares + s*s + t*t)//2
        hits += eq*outside
    return hits


def counts(rows, audit):
    n, d, t = four.matched_moments(rows, audit)
    if not n:
        return 0, 0, 0, 0, 0
    sizes = [r.total() for r in rows]
    p = pair_projections(rows, sizes, audit)
    words = set().union(*(set(r) for r in rows))
    q = sum(four.quadruples([r[w] for r in rows if r[w]], audit) for w in words)
    assert all(0 <= h <= n*m for h, m in zip((p, t, d, q), MULTIPLICITIES, strict=True))
    assert 6*q <= p and 4*q <= t and 3*q <= d
    return n, p, t, d, q


def states(m2, m3, m4):
    return ((m2, (1+5*m2)/6, (2+4*m2)/6),
            (m3, (m2+m3)/2, m2),
            (m2*m2, (m2+2*m3)/3, (1+2*m2)/3),
            (m4, m3, m2))


def project(rows, sites, stock, moments, audit, budget):
    pages, identity = defaultdict(dict), {}
    for r in rows:
        p, g, l, k, w = (r[t] for t in ('page', 'group', 'locus', 'fold', 'word'))
        assert identity.setdefault(p, (g, k)) == (g, k)
        if (l, r['i']) in sites and w in stock[k]:
            line = pages[p].setdefault(l, defaultdict(Counter))
            line[r['role'], int(bool(r['kind']))][w] += 1
    groups = defaultdict(dict)
    for p, lines in sorted(pages.items()):
        budget()
        g, k = identity[p]
        for c in sorted(set().union(*(set(z) for z in lines.values()))):
            x = counts([z[c] for z in lines.values() if c in z], audit)
            if x[0]:
                groups[g][(p, *c)] = (x, states(*moments[k][c]))
    return dict(sorted(groups.items()))


def group_data(groups):
    result = {}
    for g, cells in groups.items():
        totals = tuple(map(sum, zip(*(r[0] for r in cells.values()), strict=True)))
        n = totals[0]
        obs = [F(h, n*m) for h, m in zip(totals[1:], MULTIPLICITIES, strict=True)]
        weights = [(F(x[0], n), law) for x, law in cells.values()]
        result[g] = dict(totals=totals, observed=obs, weights=weights)
    return result


def segments(weight, anchor, response, maximum):
    a = anchor[1]-anchor[0]
    assert 2*a == anchor[2]-anchor[0] and a >= 0
    x, y = response[1]-response[0], response[2]-response[1]
    assert x >= 0 and y >= 0
    if not a:
        assert x == y == 0
        return []
    if (x > y and not maximum) or (x < y and maximum):
        return [(weight*a, weight*(x+y)/2, 2)]
    return [(weight*a, weight*x, 1), (weight*a, weight*y, 1)]


def bands(cells, baseline, observed, j, k, guard, audit):
    cap = sum(w*(law[j][2]-law[j][0]) for w, law in cells)
    left = max(F(0), observed[j]-baseline[j]-MARGINS[j]-guard)
    right = min(cap, observed[j]-baseline[j]+MARGINS[j]+guard)
    if left > right:
        return None
    bounds = []
    for maximum, target in ((False, left), (True, right)):
        items = [item for w, law in cells for item in segments(w, law[j], law[k], maximum)]
        bounds.append(baseline[k]+relaxed.optimize(items, target, maximum, audit))
    assert bounds[0] <= bounds[1]
    return bounds


def panel(data, guard, audit, all_four):
    n = len(data)
    observed = [sum(r['observed'][i] for r in data)/n for i in range(4)]
    cells = [(w/n, law) for r in data for w, law in r['weights']]
    baseline = [sum(w*law[i][0] for w, law in cells) for i in range(4)]
    answer = {}
    for k in (2, 3) if all_four else (2,):
        low_pair = bands(cells, baseline, observed, 0, k, guard, audit)
        low_triple = bands(cells, baseline, observed, 1, k, guard, audit)
        z = dict(pair_bound=None if low_pair is None else list(map(str, low_pair)),
                 triple_bound=None if low_triple is None else list(map(str, low_triple)))
        if low_pair is None or low_triple is None:
            z['status'] = 'ANCHORS_UNMATCHABLE'
        else:
            lo, hi = max(low_pair[0], low_triple[0]), min(low_pair[1], low_triple[1])
            gap = max(lo-observed[k], observed[k]-hi)
            if lo > hi:
                status = 'DISJOINT_BOUNDS'
            elif gap <= MARGINS[k]+guard:
                status = 'OPEN'
            else:
                status = 'TOO_LOW' if observed[k] < lo else 'TOO_HIGH'
            z.update(status=status, intersection=list(map(str, (lo, hi))), gap=str(gap))
        answer[NAMES[k]] = z
    return dict(observed=list(map(str, observed)), baseline=list(map(str, baseline)), endpoints=answer)


def decision(views):
    if not all(z['support'] for z in views.values()):
        return 'UNASSESSABLE', []
    panels = [r for z in views.values() for r in z['panels'].values()]
    failed = []
    for name in NAMES[2:]:
        status = {r['endpoints'].get(name, {}).get('status') for r in panels}
        if len(status) == 1 and next(iter(status)) in ('TOO_LOW', 'TOO_HIGH', 'DISJOINT_BOUNDS'):
            if all(r['stable'] for r in panels):
                failed.append(name)
    if failed:
        return 'ROBUST_FOURTH_ORDER_COPY_OBSTRUCTION', failed
    if all(r['endpoints']['DOUBLE']['status'] == 'ANCHORS_UNMATCHABLE' and r['stable'] for r in panels):
        return 'ROBUST_ANCHOR_OBSTRUCTION', []
    if all(r['stable'] and all(z['status'] == 'OPEN' for z in r['endpoints'].values()) for r in panels):
        return 'OUTER_CAPACITY_OPEN', []
    return 'UNRESOLVED', []


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = edits.parse_records(raw, split, folds, audit, budget, owned)
    rows = {v: matched.whole.project(r, audit, budget) for v, r in entries.items()}
    _, lineage = aligned.alignment(entries, audit, budget, owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT', decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={}, alignment=lineage, source_policy_counts=policy)
    sites, identities = aligned_scope.match_slots(rows, lineage)
    fits, training = {}, {}
    for v, rs in rows.items():
        fits[v], training[v] = {}, {}
        for k in sorted({r['fold'] for r in rs}):
            budget()
            build = [r for r in rs if r['fold'] != k]
            assert not ({r['group'] for r in rs if r['fold'] == k} & {r['group'] for r in build})
            fits[v][k], training[v][str(k)] = matched.prior.fit(build, audit, budget)
    stock = {k: set.intersection(*(f[k]['stock'] for f in fits.values())) for k in next(iter(fits.values()))}
    views, signatures = {}, []
    for v, rs in rows.items():
        moments = {}
        for k, f in fits[v].items():
            probabilities = learned.marginal(f, stock[k], audit)
            moments[k] = {c: tuple(F(round(fsum(p**j for p in law.values())*relaxed.SCALE), relaxed.SCALE)
                                    for j in (2, 3, 4)) for c, law in probabilities.items()}
        groups = project(rs, sites[v], stock, moments, audit, budget)
        signatures.append({g: {k: z[0] for k, z in cs.items()} for g, cs in groups.items()})
        data = group_data(groups)
        n, p, t, d, q = tuple(map(sum, zip(*(r['totals'] for r in data.values()), strict=True))) if data else (0,)*5
        support = len(data) >= 20 and n >= 10000 and p >= 100 and t >= 25 and d >= 25
        panels = {}
        if support:
            for omit in (None, *data):
                budget()
                s = [r for g, r in data.items() if g != omit]
                a, b, c = [panel(s, guard, audit, q >= 25) for guard in (-GUARD, F(0), GUARD)]
                statuses = [{k: v['status'] for k, v in z['endpoints'].items()} for z in (a, b, c)]
                panels[omit or 'FULL'] = b | dict(stable=statuses[0] == statuses[1] == statuses[2])
        ledger = {g: [[list(k), list(x), [[str(a) for a in row] for row in law]] for k, (x, law) in cs.items()]
                  for g, cs in groups.items()}
        views[v] = dict(support=support, counts=[n, p, t, d, q], groups=len(data), panels=panels,
                        ledger=ledger, training=training[v])
        checkpoint(dict(view=v, support=support, groups=len(data), panels=len(panels)))
    assert signatures[0] == signatures[1]
    status, failed = decision(views)
    return dict(outcome=status, decision=dict(status=status, robust_failed_endpoints=failed), views=views,
                alignment=dict(lines=lineage['lines'], agreed_roles=len(identities)), source_policy_counts=policy)


def direct(words):
    a, b, c, d = words
    return (sum(x == y for x, y in combinations(words, 2)),
            sum(x == y == z for x, y, z in combinations(words, 3)),
            (a == b and c == d)+(a == c and b == d)+(a == d and b == c),
            int(a == b == c == d))


def qualify():
    four.qualify()
    rows = [Counter(a=2,b=1), Counter(a=1,b=3), Counter(b=4), Counter(a=1,c=2), Counter(a=2,c=1)]
    lists = [list(r.elements()) for r in rows]
    truth = [sum(col) for col in zip(*[(1, *direct(words)) for lines in combinations(lists, 4)
                                       for words in product(*lines)], strict=True)]
    ps = (F(1, 5), F(1, 5), F(3, 5))
    law = states(*(sum(p**j for p in ps) for j in (2, 3, 4)))
    for k, labels in enumerate(((0,1,2,3), (0,0,1,2), (0,0,1,1))):
        expected = [F(0)]*4
        for pick in product(range(3), repeat=4-k):
            prob = F(1)
            for j in pick:
                prob *= ps[j]
            values = direct([pick[i] for i in labels])
            for j, (v, m) in enumerate(zip(values, MULTIPLICITIES, strict=True)):
                expected[j] += prob*v/m
        assert tuple(expected) == tuple(z[k] for z in law)
    for audit in (False, True):
        assert counts(rows, audit) == tuple(truth)
        assert segments(F(1), (F(0), F(1,2), F(1)), (F(0), F(3,4), F(1)), False) == [(F(1,2), F(1,2), 2)]
        assert relaxed.optimize([(F(1,2), F(1,2), 2)], F(3,4), False, audit) == F(3,4)
        assert relaxed.optimize([(F(1,2), F(3,4), 1), (F(1,2), F(1,4), 1)], F(3,4), True, audit) == F(7,8)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for r,split,folds in bound.fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(v['support'] and v['panels'] and v['counts'][4]>=25 for v in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['all four exact observed moments','component-label enumeration for all link states','exact hull extrema with dual check','full invented aligned bounds and audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys() & reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
