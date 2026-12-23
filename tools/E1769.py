"""Bound frequency ranks of equal words under word-independent copy links."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1768 as previous

aligned_scope, bound, matched = previous.aligned_scope, previous.bound, previous.matched
base, page, edits, aligned, encode = previous.base, previous.page, previous.edits, previous.aligned, previous.encode
learned, relaxed = previous.learned, previous.relaxed
SOURCE = previous.SOURCE
OUT = 'results/E1769'
REG = 'data/metadata/E1769_registration.json'
PROTOCOL = 'experiments/E1769_COPY_REPEAT_RANK_PROTOCOL.md'
CODE = 'tools/E1769.py'
PAIR_MARGIN = relaxed.PAIR_MARGIN
RANK_MARGIN = F(1, 20)
GUARD = F(1, 10**9)


def rank_model(weights, audit):
    total = sum(weights.values())
    assert total > 0 and all(w >= 0 for w in weights.values())
    if audit:
        mass = {w: n*w for w, n in Counter(weights.values()).items()}
        below = total
        ranks = {}
        for weight, m in sorted(mass.items(), reverse=True):
            below -= m
            ranks[weight] = F(2*below+m, 2*total)
        assert below == 0
        ranks = {k: ranks[w] for k, w in weights.items()}
    else:
        below, ranks = 0, {}
        for w, keys in groupby(sorted(weights, key=weights.get), key=weights.get):
            keys = list(keys)
            mass = len(keys)*w
            ranks.update(dict.fromkeys(keys, F(2*below+mass, 2*total)))
            below += mass
        assert below == total
    assert sum(w*ranks[k] for k, w in weights.items()) == F(total, 2)
    p2 = F(sum(w*w for w in weights.values()), total*total)
    moment = sum(w*w*ranks[k] for k, w in weights.items())/(total*total)
    assert 0 <= moment <= min(F(1,2), p2)
    return ranks, p2, moment


def count_cell(rows, ranks, audit):
    sizes = [r.total() for r in rows]
    count = (sum(sizes)**2-sum(x*x for x in sizes))//2
    if audit:
        words = set().union(*(set(r) for r in rows))
        hits = {w: ((sum(r[w] for r in rows))**2-sum(r[w]**2 for r in rows))//2 for w in words}
    else:
        seen, hits = Counter(), Counter()
        for row in rows:
            for w, n in row.items():
                hits[w] += n*seen[w]
            seen.update(row)
    equal = sum(hits.values())
    rank_sum = sum(n*ranks[w] for w, n in hits.items())
    assert 0 <= rank_sum <= equal <= count
    return count, equal, rank_sum, relaxed.geometry(sizes)[0]


def project(rows, sites, stock, laws, audit, budget):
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
            ranks, p2, moment = laws[k][c]
            x = count_cell([z[c] for z in lines.values() if c in z], ranks, audit)
            if x[0]:
                groups[g][(p, *c)] = (*x, p2, moment)
    return dict(sorted(groups.items()))


def group_data(groups):
    out = {}
    for g, cells in groups.items():
        n, h, rank_sum = [sum(r[i] for r in cells.values()) for i in range(3)]
        base_pair = sum(nc*p2 for nc, _, _, _, p2, _ in cells.values())/n
        base_rank = sum(nc*s for nc, _, _, _, _, s in cells.values())/n
        links = [((1-p2)/n, (F(1,2)-s)/n, m) for _, _, _, m, p2, s in cells.values() if p2 < 1]
        assert all(m >= 0 and 0 <= c <= w for w, c, m in links)
        out[g] = dict(n=n, h=h, pair=F(h,n), rank=rank_sum/n, base_pair=base_pair, base_rank=base_rank, links=links)
    return out


def hull(base_pair, base_rank, items, a, b, maximum, audit):
    sign = -1 if maximum else 1
    order = sorted((sign*c/w,w,m) for w,c,m in items if m)
    x, y = F(0), F(0)
    candidates = []
    if a == 0:
        candidates.append((base_rank/base_pair, F(0)))
    for r, w, m in order:
        slope = sign*r
        right = x+w*m
        if right >= a and x <= b:
            for v in (max(a,x), min(b,right)):
                candidates.append(((base_rank+y+slope*(v-x))/(base_pair+v), v))
        x, y = right, y+slope*(right-x)
        if x >= b:
            break
    assert candidates
    rate, v = (max if maximum else min)(candidates)
    exact = relaxed.optimize(items, v, maximum, audit)
    assert rate*(base_pair+v) == base_rank+exact
    return rate, base_pair+v


def panel(data, guard, audit):
    n = len(data)
    pair, rank, base_pair, base_rank = [sum(r[k] for r in data)/n
                                      for k in ('pair', 'rank', 'base_pair', 'base_rank')]
    items = [(w/n, c/n, m) for r in data for w,c,m in r['links']]
    cap = sum(w*m for w,_,m in items)
    a = max(F(0), pair-base_pair-PAIR_MARGIN-guard)
    b = min(cap, pair-base_pair+PAIR_MARGIN+guard)
    z = dict(pair=str(pair), rank=str(rank/pair), iid_pair=str(base_pair), iid_rank=str(base_rank/base_pair),
             pair_capacity=list(map(str, (base_pair, base_pair+cap))))
    if a > b:
        return z | dict(status='PAIR_UNMATCHABLE')
    lo, xl = hull(base_pair, base_rank, items, a, b, False, audit)
    hi, xh = hull(base_pair, base_rank, items, a, b, True, audit)
    assert lo <= hi
    r = rank/pair
    gap = max(lo-r, r-hi)
    status = 'OPEN' if gap <= RANK_MARGIN+guard else 'TOO_LOW' if r < lo else 'TOO_HIGH'
    return z | dict(status=status, bounds=list(map(str, (lo,hi))), bound_pair_rates=list(map(str, (xl,xh))), gap=str(gap))


def decision(views):
    if not all(v['support'] for v in views.values()):
        return 'UNASSESSABLE'
    panels = [p for v in views.values() for p in v['panels'].values()]
    statuses = {p['status'] for p in panels}
    if len(statuses) == 1 and all(p['stable'] for p in panels):
        return {'OPEN': 'SPECTRUM_CAPACITY_OPEN', 'TOO_LOW': 'ROBUST_REPEAT_RANK_TOO_LOW',
                'TOO_HIGH': 'ROBUST_REPEAT_RANK_TOO_HIGH', 'PAIR_UNMATCHABLE': 'ROBUST_PAIR_CAPACITY_FAILURE'}[statuses.pop()]
    return 'UNRESOLVED'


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
        laws = {}
        for k, f in fits[v].items():
            probabilities = learned.marginal(f, stock[k], audit)
            laws[k] = {c: rank_model({w: round(p*relaxed.SCALE) for w,p in law.items()}, audit)
                       for c, law in probabilities.items()}
        groups = project(rs, sites[v], stock, laws, audit, budget)
        signatures.append({g: {k: (z[0],z[1],z[3]) for k,z in cs.items()} for g,cs in groups.items()})
        data = group_data(groups)
        n, h = [sum(r[k] for r in data.values()) for k in ('n','h')]
        support = len(data) >= 20 and n >= 10000 and h >= 100
        panels = {}
        if support:
            for omit in (None, *data):
                budget()
                subset = [r for g,r in data.items() if g != omit]
                if not sum(r['h'] for r in subset):
                    panels[omit or 'FULL'] = dict(status='NO_REPEATS', stable=False)
                    continue
                a,b,c = [panel(subset, guard, audit) for guard in (-GUARD,F(0),GUARD)]
                panels[omit or 'FULL'] = b | dict(stable=a['status']==b['status']==c['status'])
        ledger = {g: [[list(k), [str(u) for u in z]] for k,z in cs.items()] for g,cs in groups.items()}
        views[v] = dict(support=support, counts=[n,h], groups=len(data), panels=panels, ledger=ledger, training=training[v])
        checkpoint(dict(view=v, support=support, groups=len(data), panels=len(panels)))
    assert signatures[0] == signatures[1]
    status = decision(views)
    return dict(outcome=status, decision=dict(status=status), views=views,
                alignment=dict(lines=lineage['lines'], agreed_roles=len(identities)), source_policy_counts=policy)


def qualify():
    weights = {'a': 1, 'b': 2, 'c': 2, 'd': 5}
    desired = {'a':F(1,20), 'b':F(3,10), 'c':F(3,10), 'd':F(3,4)}
    a,b = F(1,8),F(3,4)
    items = [(F(1,4),F(1,8),2),(F(1,4),F(3,16),2)]
    for audit in (False, True):
        rank,p2,m = rank_model(weights,audit)
        assert rank == desired and p2 == F(17,50) and m == F(53,250)
        x = [Counter(a=1,b=2),Counter(b=2,c=1),Counter(a=2,c=1)]
        assert count_cell(x,rank,audit) == (27,7,F(8,5),4)
        assert hull(F(1,4),F(1,8),items,a,b,False,audit) == (F(1,2),F(3,8))
        assert hull(F(1,4),F(1,8),items,a,b,True,audit) == (F(2,3),F(3,4))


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
    assert all(v['support'] and v['panels'] for v in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact weighted ties and pair rank moments','known-answer fractional hull extrema','hard link-cap geometry','full invented aligned rank and dual audit']))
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
