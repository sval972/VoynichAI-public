"""Capacity of finite exact or edited shared spelling seeds, at fixed role marginals."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import ceil, floor
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1985 as triple
from tools import E1986 as role

ref, base, page, encode, markers = triple.ref, triple.base, triple.page, triple.encode, triple.markers
SOURCE, VIEWS, Q = triple.SOURCE, triple.VIEWS, triple.Q
PAIR = triple.PAIR_MARGIN
THIRD = triple.TRIPLE_MARGIN
OUT = "results/E1991"
REG = "data/metadata/E1991_registration.json"
PROTOCOL = "experiments/E1991_SHARED_EDIT_SEEDS_PROTOCOL.md"
CODE = "tools/E1991.py"
MODELS = ("EXACT_SEEDS", "EDIT_SEEDS")
EVENTS = ("EXACT", "SUBSTITUTION", "INDEL")
COUNTS = {"ZL_EVA": (30633, 1971440, 1116), "IT_EVA": (220169, 39207472, 11204)}


def event_masses(left, right, graph, audit):
    exact = sum(n * right.get(w, 0) for w, n in left.items())
    if audit:
        near = [sum(n * sum(right.get(x, 0) for x in adj.get(w, ())) for w, n in left.items())
                for adj in graph.neighbors]
    else:
        near = [sum(left[a]*right[b] + left[b]*right[a] for a, b in edges)
                for edges in graph.edges]
    return [exact, *near]


def emission_rows(common, graph, audit):
    rows = {w: {w: n} for w, n in common.items()}
    degrees = Counter(w for adj in graph.neighbors for w in rows for x in adj.get(w, ()) if x in rows)
    edge_set = (e for group in graph.edges for e in group if all(w in rows for w in e))
    for u, v in edge_set:
        n = min(common[u]//degrees[u], common[v]//degrees[v])
        if n:
            rows[u][v] = rows[v][u] = n
            rows[u][u] -= n
            rows[v][v] -= n
    assert all(sum(row.values()) == common[w] and row[w] >= 0 for w, row in rows.items())
    if audit:
        columns = Counter()
        for row in rows.values():
            columns.update(row)
        assert columns == common
    return rows


def row_events(row, edge_ids, graph, audit):
    if audit:
        exact = sum(n*n for n in row.values())
        return [exact, *(sum(n * sum(row.get(v, 0) for v in adj.get(w, ())) for w, n in row.items())
                         for adj in graph.neighbors)]
    out = [sum(n*n for n in row.values()), 0, 0]
    for a, b in combinations(sorted(row), 2):
        event = edge_ids.get((a, b))
        if event is None:
            event = edge_ids.get((b, a))
        if event is not None:
            out[event] += 2 * row[a] * row[b]
    return out


def outward(n, d):
    return [n * Q // d, -((-n * Q) // d)]


def coefficients(common, graph, edge_ids, audit):
    b = sum(common.values())
    if not b:
        return [[[0, 0] for _ in range(4)] for _ in MODELS]
    baseline = event_masses(common, common, graph, audit)
    cube = sum(n**3 for n in common.values())
    exact = [outward(u, b*b) for u in (b*b-baseline[0], -baseline[1], -baseline[2])]
    exact.append(outward(b**3 - 3*b*baseline[0] + 2*cube, b**3))
    edit = [outward(-u, b*b) for u in baseline] + [outward(2*cube, b**3)]
    rows = emission_rows({w: n for w, n in common.items() if n}, graph, audit)
    for w, row in rows.items():
        n = common[w]
        mass = row_events(row, edge_ids, graph, audit)
        for j, val in enumerate(mass):
            lo, hi = outward(val, b*n)
            edit[j][0] += lo
            edit[j][1] += hi
        second = sum(common[v]*k*k for v, k in row.items())
        third = sum(k**3 for k in row.values())
        lo, hi = outward(b*third - 3*n*second, b*b*n*n)
        edit[3][0] += lo
        edit[3][1] += hi
    assert all(0 <= hi-lo <= len(rows)+1 for row in (exact, edit) for lo, hi in row)
    return [exact, edit]


def triple_counts(target, laws, audit):
    stocks = defaultdict(Counter)
    roles = defaultdict(Counter)
    for p in target:
        stocks[p.line][p.word] += 1
        roles[p.line][p.cell[1]] += 1
    labels = sorted(stocks)
    counts = [stocks[k].total() for k in labels]
    _, n, _ = triple.centers(counts, counts, audit)
    if not n:
        return 0, 0, 0
    words = laws[next(iter(laws))]
    raw = sum(triple.centers([stocks[k][w] for k in labels], counts, audit)[1]
              for w in {p.word for p in target})
    centered = sum(triple.centers(
        [Q*stocks[k][w] - sum(times * laws[r][w] for r, times in roles[k].items()) for k in labels],
        counts, audit)[1] for w in words)
    return n, raw, centered


def part(target, donors, fit, graph, edge_ids, audit):
    observed = role.role_counts(target, graph, audit)
    cross = {k: x for k, x in observed.items() if k[0] != k[1]}
    present = sorted({p.cell[1] for p in target})
    profiles = ref.local_profiles(donors, fit, present, audit) if present else {}
    laws = {r: triple.integer_law(q, audit) for r, q in profiles.items()}
    cross_n = sum(x[0] for x in cross.values())
    baseline = [0, 0, 0]
    for (a, b), (n, *_) in cross.items():
        for j, val in enumerate(event_masses(laws[a], laws[b], graph, audit)):
            baseline[j] += n * val
    third_n, raw, centered = triple_counts(target, laws, audit)
    row = dict(familiar=len(target), pairs=sum(x[0] for x in observed.values()),
               all_hits=[sum(x[i+1] for x in observed.values()) for i in range(3)],
               cross=cross_n, cross_hits=[sum(x[i+1] for x in cross.values()) for i in range(3)],
               cross_baseline=baseline, triples=third_n, raw_triple=raw, centered=centered,
               geometry=sha256(encode([(p.line, p.index) for p in target])).hexdigest())
    if not (cross_n or third_n):
        return row
    common = {w: min(law[w] for law in laws.values()) for w in fit.familiar}
    return row | dict(common_mass=sum(common.values()), coefficients=coefficients(common, graph, edge_ids, audit))


def group_moments(parts):
    by_event = [[p for p in parts if p["cross"]]]*3 + [[p for p in parts if p["triples"]]]
    totals = []
    for j, rows in enumerate(by_event):
        if not rows:
            totals.append(None)
            continue
        key = "cross" if j < 3 else "triples"
        n = sum(p[key] for p in rows)
        if j < 3:
            target = F(sum(p["cross_hits"][j]*Q**2 - p["cross_baseline"][j] for p in rows), n*Q**2)
        else:
            target = F(sum(p["centered"] for p in rows), n*Q**3)
        bounds = [[F(sum(p["coefficients"][i][j][side] * p[key] for p in rows), n*Q)
                   for side in (0, 1)] for i in range(2)]
        totals.append((n, target, bounds))
    cap = min((p["common_mass"] for p in by_event[0]+by_event[3]), default=Q)
    return F(cap, Q), totals


def sample(groups, model):
    cap = min(g[0] for g in groups)
    conditions = []
    for j in range(4):
        rows = [x[1][j] for x in groups if x[1][j] is not None]
        assert rows
        n = len(rows)
        target = sum(r[1] for r in rows)/n
        coeff = [sum(r[2][model][k] for r in rows)/n for k in (0, 1)]
        conditions.append((target, coeff, PAIR if j < 3 else THIRD))
    return cap, conditions


def constrain(criteria, cap, inward):
    lo, hi = F(0), cap
    for observed, coeff, margin in criteria:
        lower_k, upper_k = coeff if inward else coeff[::-1]
        for k, bound in ((lower_k, observed-margin), (-upper_k, -observed-margin)):
            if k > 0:
                lo = max(lo, bound/k)
            elif k < 0:
                hi = min(hi, bound/k)
            elif bound > 0:
                return None
    return (lo, hi) if lo <= hi else None


def integer_root(n, exponent):
    lo, hi = 0, 1 << ((n.bit_length()+exponent-1)//exponent)
    while lo < hi:
        mid = (lo+hi+1)//2
        if mid**exponent <= n:
            lo = mid
        else:
            hi = mid-1
    assert lo**exponent <= n < (lo+1)**exponent
    return lo


def seed_counts(two, three, cap):
    if two is None or three is None:
        return None
    a, b = (x**3 for x in two)
    c, d = (x**2 for x in three)
    power = cap**6
    if a == c == 0:
        return [1, None], (F(0), F(0))
    if d == 0:
        return None
    lo = max(1, ceil(a/d))
    caps = []
    if a:
        caps.append(integer_root(floor(power/a), 3))
    if c:
        caps += [floor(b/c), integer_root(floor(power/c), 4)]
    hi = min(caps)
    if lo > hi:
        return None

    def limits(m):
        return max(a, m*c), min(b, m*d, power/m**3)

    assert limits(lo)[0] <= limits(lo)[1] and limits(hi)[0] <= limits(hi)[1]
    assert lo == 1 or limits(lo-1)[0] > limits(lo-1)[1]
    assert limits(hi+1)[0] > limits(hi+1)[1]
    return [lo, hi], limits(lo)


def describe(samples):
    cap = min(s[0] for s in samples)
    two = [q for _, c in samples for q in c[:3]]
    three = [c[3] for _, c in samples]
    panels = []
    for inward in (False, True):
        pairs = constrain(two, cap**2, inward)
        triples = constrain(three, cap**3, inward)
        solution = seed_counts(pairs, triples, cap)
        panels.append(dict(
            pairs=None if pairs is None else [str(x) for x in pairs],
            triple=None if triples is None else [str(x) for x in triples],
            individual_pairs=[constrain([q],cap**2,inward) is not None for q in two],
            counts=None if solution is None else solution[0],
            strength_cube_at_first_count=None if solution is None else [str(x) for x in solution[1]]))
    outer, inner = panels
    assert inner["counts"] is None or outer["counts"] is not None
    status = "EXCLUDED" if outer["counts"] is None else "CONSTRUCTIBLE" if inner["counts"] is not None else "OPEN"
    return dict(cap=str(cap), status=status, outward=outer, inward=inner)


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    views, moments = {}, {}
    for v in VIEWS:
        group_rows = defaultdict(lambda: defaultdict(list))
        fold_of = {}
        for locus, r in sorted(entries[v].items()):
            g, f = r["group"], r["fold"]
            assert fold_of.setdefault(g, f) == f
            group_rows[g][r["page"]].extend(ref.half.span(locus, r["tokens"]))
        ledger = {}
        for f in sorted(set(fold_of.values())):
            fit = ref.hidden.WidthFit([row for g, book in group_rows.items() if fold_of[g] != f
                                       for seq in book.values() for row in seq])
            graph = ref.Graph(fit.familiar, audit)
            edges = {e: j+1 for j, group in enumerate(graph.edges) for e in group}
            for g, book in sorted(group_rows.items()):
                if fold_of[g] != f:
                    continue
                pages = ledger[g] = {}
                for p, rows in book.items():
                    both = ref.parity.divide(rows, audit)
                    held = [[r for r in side if r.word in fit.familiar] for side in both] if both else []
                    pages[p] = dict(status="SCORED" if both else "INSUFFICIENT_PARITY_LINES", parts=[
                        part(seq, held[1-i], fit, graph, edges, audit) for i, seq in enumerate(held)])
                    budget()
                checkpoint(dict(view=v, group=g, stage="SEED_MOMENTS", pages=len(book)))
        parts = {g: ref.full.all_parts(b) for g, b in ledger.items()}
        totals = {key: sum(r[key] for seq in parts.values() for r in seq)
                  for key in ("familiar", "pairs", "cross", "triples", "raw_triple")}
        totals["parts"] = sum(len(seq) for seq in parts.values())
        totals["all_hits"] = [sum(r["all_hits"][i] for seq in parts.values() for r in seq) for i in range(3)]
        if not owned:
            assert tuple(totals[k] for k in ("cross", "triples", "raw_triple")) == COUNTS[v]
            n, pairs, hits, _ = triple.prior.EXPECTED[v]
            assert [totals[k] for k in ("familiar", "pairs", "all_hits")] == [n, pairs, hits]
        groups = {g: group_moments(seq) for g, seq in parts.items()}
        moments[v] = {g: data for g, data in groups.items() if any(data[1])}
        pair_groups = sum(x[1][0] is not None for x in groups.values())
        triple_groups = sum(x[1][3] is not None for x in groups.values())
        passed = (pair_groups >= 25 and totals["cross"] >= 5000
                  and triple_groups >= 25 and totals["triples"] >= 100000)
        views[v] = dict(ledger=ledger, totals=totals, support=dict(passes=passed, pair_groups=pair_groups,
                                                                 triple_groups=triple_groups))
    if not owned:
        assert sum(len(book) for v in views.values() for book in v["ledger"].values()) == 183
        assert sum(v["totals"]["parts"] for v in views.values()) == 252
    result = dict(views=views, source_policy_counts=policy, protected_access=False, quanta=Q)
    if not all(view["support"]["passes"] for view in views.values()):
        return result | dict(outcome="UNASSESSABLE")
    group_ids = sorted({g for seq in moments.values() for g in seq})
    panels, decisions = {}, {}
    for i, mode in enumerate(MODELS):
        def subset(dropped):
            each = {v: sample([d for g,d in groups.items() if g != dropped], i)
                    for v, groups in moments.items()}
            return {v: describe([s]) for v, s in each.items()} | {"COMMON": describe(list(each.values()))}
        full = subset(None)
        deletions = {g: subset(g) for g in group_ids}
        plain = {v: dict(cap=str(b), targets=[str(x[0]) for x in c],
                         coefficients=[[str(k) for k in x[1]] for x in c]) for v, (b, c) in
                 ((v, sample(list(book.values()), i)) for v, book in moments.items())}
        decisions[mode] = {v: p["status"] if all(x[v]["status"] == p["status"] for x in deletions.values())
                           else "DELETION_SENSITIVE" for v, p in full.items()}
        panels[mode] = dict(full=full, deletion=deletions, parameters=plain)
        budget()
    return result | dict(outcome="ASSESSED", decisions=decisions, panels=panels)


def qualify():
    common = {"a": 8, "b": 4, "ab": 5, "bb": 3, "ccc": 11}
    graph = ref.Graph(common, False)
    edges = {e: j+1 for j, group in enumerate(graph.edges) for e in group}
    states = [{w: int(w == a) for w in common} for a in common]
    rows = emission_rows(common, graph, True)
    edited = [{w: F(rows[a].get(w,0),common[a]) for w in common} for a in common]
    result = coefficients(common, graph, edges, False)
    assert result == coefficients(common, graph, edges, True)
    scale = sum(common.values())
    prior = {w: F(n,scale) for w,n in common.items()}
    for law, bounds in zip((states, edited), result, strict=True):
        deltas = [{w: F(k[w])-prior[w] for w in common} for k in law]
        assert all(sum(p*d[w] for p,d in zip(prior.values(),deltas,strict=True)) == 0 for w in common)
        role_a = dict(prior)
        role_b = {w: (prior[w]+F(w=="b"))/2 for w in common}
        rho = F(1,4)
        for m in (1,2):
            sums = [F(0) for _ in range(4)]
            for ids in product(range(len(law)), repeat=m):
                prob = F(1)
                for i in ids:
                    prob *= list(prior.values())[i]
                delta = {w: sum(deltas[i][w] for i in ids)*rho/m for w in common}
                for r in (role_a, role_b):
                    conditional = [p+delta[w] for w,p in r.items()]
                    assert min(conditional) >= 0 and sum(conditional) == 1
                for j,val in enumerate(event_masses(delta, delta, graph, True)):
                    sums[j] += prob*val
                sums[3] += prob*sum(x**3 for x in delta.values())
            for j,(n,(lo,hi)) in enumerate(zip(sums,bounds,strict=True)):
                scale_m = rho*rho/m if j < 3 else rho**3/m**2
                assert F(lo,Q)*scale_m <= n <= F(hi,Q)*scale_m
    assert result[0][1][1] < 0 and result[1][1][0] > 0
    assert constrain([(F(-1,4), [F(-1,2),F(-1,4)], F(0))], F(1), False) == (F(1,2), F(1))
    assert constrain([(F(-1,4), [F(-1,2),F(-1,4)], F(0))], F(1), True) is None
    assert constrain([(F(1,4), [F(0), F(0)], F(1,8))], F(1), False) is None
    a = seed_counts((F(1,32),F(1,32)), (F(1,256),F(1,256)),F(1))
    assert a == ([2,2],(F(1,32768),F(1,32768)))
    assert seed_counts((F(1,32),F(1,32)),(F(1,256),F(1,256)),F(1,8)) is None
    assert seed_counts((F(0),F(1)),(F(0),F(1)),F(0)) == ([1,None],(F(0),F(0)))
    for cap in (F(1,2),F(1)):
        s = (F(1,18), F(1,9))
        for t in ((F(0), F(1,16)), (F(1,16),F(1,8)), (F(1,24),F(1,23))):
            res = seed_counts(s,t,cap)
            brute = [m for m in range(1,19) if max(s[0]**3,m*t[0]**2)<=min(s[1]**3,m*t[1]**2,cap**6/m**3)]
            assert (None if not brute else [min(brute),max(brute)]) == (None if res is None else res[0])


def fixture():
    yield from ref.hidden.fixture()


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=600:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise



def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json', dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path, 'xb') as stream:
            for row, split, folds in fixture():
                stream.write(encode(row))
        for audit in (False, True):
            receipt = run_once(path, base.sha(path), split, folds, out, audit, '0'*40, True)
        assert receipt['status'] == 'AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert result["outcome"] == "ASSESSED"
        assert set(result["decisions"]) == set(MODELS)
    except BaseException as error:
        base.write(out+'/original_owned_failure.json', dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out+'/qualification.json', dict(status='PASS', source_payload_reads=0, complete=receipt,
        checks=['exact stationary rows and conditional marginals', 'pair and triple moment enumeration',
                'signed intervals and integer ranges', 'both complete and supported invented phases']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS', json.dumps(dict(phase_started=False)))
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
