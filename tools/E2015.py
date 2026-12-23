"""Certify whether additive widths admit fixed-capacity whole-word wrapping."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1930 as attached, E1938 as inference

base, page, encode, markers = attached.base, attached.page, attached.encode, attached.markers
context, SOURCE, LINKS = attached.context, attached.SOURCE, attached.LINKS
OUT = "results/E2015"
REG = "data/metadata/E2015_registration.json"
PROTOCOL = "experiments/E2015_ADDITIVE_WRAP_PROTOCOL.md"
CODE = "tools/E2015.py"
REPRESENTATIONS = ("TYPED", "CANONICAL")
MARGIN = .05


def simplex(matrix, rhs, target, budget):
    """Maximize target*x with matrix*x<=rhs and x>=0, starting at zero."""
    assert len(matrix) == len(rhs) and min(rhs) >= 0
    n = len(target)
    values = list(map(F, rhs))
    rows = [list(map(F, row)) for row in matrix]
    cost = list(map(F, target))
    objective = F(0)
    basic = list(range(n, n + len(matrix)))
    free = list(range(n))
    for step in range(4096):
        active = [j for j, c in enumerate(cost) if c > 0]
        if not active:
            primal = [F(0)] * n
            dual = [F(0)] * len(matrix)
            for i, v in enumerate(basic):
                if v < n:
                    primal[v] = values[i]
            for j, v in enumerate(free):
                if v >= n:
                    dual[v-n] = -cost[j]
            assert min(primal) >= 0 and min(dual) >= 0
            assert objective == dot(target, primal) == dot(rhs, dual)
            assert all(dot(row, primal) <= b for row, b in zip(matrix, rhs, strict=True))
            assert all(dot(column, dual) >= c for column, c in zip(zip(*matrix, strict=True), target, strict=True))
            return objective, primal, dual
        if step % 16 == 0:
            budget()
        j = min(active, key=free.__getitem__)
        _, _, i = min((values[i]/row[j], basic[i], i)
                      for i, row in enumerate(rows) if row[j] > 0)
        pivot = rows[i][j]
        scaled = [x/pivot for x in rows[i]]
        scaled[j] = 1/pivot
        bound = values[i]/pivot
        for k, row in enumerate(rows):
            if k == i or not row[j]:
                continue
            multiplier = row[j]
            rows[k] = [x-multiplier*y for x, y in zip(row, scaled, strict=True)]
            rows[k][j] = -multiplier*scaled[j]
            values[k] -= multiplier*bound
        multiplier = cost[j]
        cost = [x-multiplier*y for x, y in zip(cost, scaled, strict=True)]
        cost[j] = -multiplier*scaled[j]
        objective += multiplier*bound
        rows[i], values[i] = scaled, bound
        basic[i], free[j] = free[j], basic[i]
    raise RuntimeError("exact pivot count limit reached")


def dot(x, y):
    return sum(a*b for a, b in zip(x, y, strict=True))


def primal_geometry(fit, overflow, budget):
    n = len(fit[0])
    matrix = [a+[-1, 0] for a in fit] + [[-x for x in b]+[1, 1] for b in overflow]
    value, x, y = simplex(matrix+[[1]*n+[0, 0]], [0]*len(matrix)+[1], [0]*(n+1)+[1], budget)
    if value > 0:
        return True, (x[:n], x[n], value)
    low, high = y[:len(fit)], y[len(fit):-1]
    size = sum(high)
    assert size >= 1 and size >= sum(low)
    low[0] += size - sum(low)
    return False, ([q/size for q in low], [q/size for q in high])


def dual_geometry(fit, overflow, budget):
    n, k = len(fit), len(overflow)
    matrix = [[-x for x in a]+list(b) for a, b in
              zip(zip(*fit, strict=True), zip(*overflow, strict=True), strict=True)]
    matrix.extend(([-1]*n+[1]*k, [1]*n+[-1]*k, [0]*n+[1]*k))
    best, x, y = simplex(matrix, [0]*(len(matrix)-1)+[1], [0]*n+[1]*k, budget)
    if best > 0:
        return False, ([q/best for q in x[:n]], [q/best for q in x[n:]])
    widths = y[:-3]
    scale = sum(widths)
    assert scale > 0
    return True, ([q/scale for q in widths], (y[-2]-y[-3])/scale, 1/scale)


def confirm(fit, overflow, feasible, proof):
    if feasible:
        w, capacity, margin = proof
        assert capacity >= 0 and margin > 0 and min(w) >= 0 and 0 < sum(w) <= 1
        assert max(dot(a, w) for a in fit) <= capacity
        assert min(dot(b, w) for b in overflow) >= capacity+margin
    else:
        a, b = proof
        assert min(a) >= 0 and min(b) >= 0 and sum(a) == sum(b) == 1
        fit_mix = [dot(a, x) for x in zip(*fit, strict=True)]
        overflow_mix = [dot(b, x) for x in zip(*overflow, strict=True)]
        assert all(x >= y for x, y in zip(fit_mix, overflow_mix, strict=True))


def runs(pairs):
    links = dict(pairs)
    followers = set(links.values())
    assert len(links) == len(followers) == len(pairs)
    result = []
    for first in sorted(links.keys() - followers):
        chain = [first]
        while chain[-1] in links:
            chain.append(links[chain[-1]])
        result.append(chain)
    assert sorted((a, b) for r in result for a, b in zip(r, r[1:])) == sorted(pairs)
    return result


def ordinal_key(pair):
    page_id, index = pair[0].rsplit(".", 1)
    return page_id, int(index)


def canonical_runs(pairs, audit):
    if audit:
        current, result = [], []
        for left, right in sorted(pairs, key=ordinal_key):
            if not current or current[-1] != left:
                current = [left]
                result.append(current)
            current.append(right)
        assert len({line for row in result for line in row}) == sum(map(len, result))
        assert sorted((a, b) for r in result for a, b in zip(r, r[1:])) == sorted(pairs)
        return sorted(result)
    return runs(pairs)


def counts(rows, representation, audit):
    column = "tokens" if representation == "TYPED" else "units"
    words = [r[column] for r in rows]
    gap = "<gap>"
    if audit:
        symbols = sorted({s for ws in words for w in ws for s in w})
        alphabet = symbols+[gap]
        fit = [[sum(word.count(s) for word in ws) for s in symbols]+[len(ws)-1] for ws in words]
        overflow = [[a+word.count(s) for a, s in zip(row[:-1], symbols, strict=True)]+[row[-1]+1]
                    for row, (word, *_) in zip(fit[:-1], words[1:], strict=True)]
    else:
        full = [Counter(s for w in ws for s in w) for ws in words]
        alphabet = sorted(set().union(*(x.keys() for x in full)))+[gap]
        for row, ws in zip(full, words, strict=True):
            row[gap] = len(ws)-1
        ext = [row+Counter(next_line[0])+Counter({gap:1})
               for row, next_line in zip(full[:-1], words[1:], strict=True)]
        fit, overflow = ([[cnt[s] for s in alphabet] for cnt in group] for group in (full, ext))
    return alphabet, fit, overflow


def decide(fit, overflow, audit, budget):
    n = len(fit[0])
    uniform = [F(1,n-1)]*(n-1)+[F(0)]
    capacity = max(dot(a, uniform) for a in fit)
    margin = min(dot(b, uniform) for b in overflow)-capacity
    if margin > 0:
        feasible, proof = True, (uniform, capacity, margin)
    else:
        solve = dual_geometry if audit else primal_geometry
        feasible, proof = solve(fit, overflow, budget)
    confirm(fit, overflow, feasible, proof)
    return feasible, margin > 0, proof


def panel(group, view, chain, rows, rep, proof_sink, audit, budget):
    alphabet, fit, overflow = counts(rows, rep, audit)
    feasible, uniform, proof = decide(fit, overflow, audit, budget)
    proof_sink(dict(group=group, view=view, first=chain[0], representation=rep,
                    feasible=feasible, certificate=serialize(proof)))
    return dict(alphabet=alphabet, fits=fit, overflows=overflow,
                feasible=feasible, uniform_feasible=uniform)


def serialize(values):
    return [str(v) if isinstance(v, F) else serialize(v) for v in values]


def describe(ledger, support, seed, audit):
    all_rows = [r for lines in ledger.values() for r in lines]
    impossible = Counter({rep:0 for rep in REPRESENTATIONS})
    uniform_impossible = impossible.copy()
    by_group = {}
    for g, records in ledger.items():
        n = 0
        for row in records:
            forms = row["representations"]
            for rep, r in forms.items():
                impossible[rep] += not r["feasible"]
                uniform_impossible[rep] += not r["uniform_feasible"]
            n += all(not x["feasible"] for x in forms.values())
        by_group[g] = [n, len(records)]
    both = sum(n for n, _ in by_group.values())
    both_feasible = sum(all(v["feasible"] for v in row["representations"].values()) for row in all_rows)
    effect = inference.interval({g:n/d for g,(n,d) in by_group.items()}, seed, audit, MARGIN)
    assert both+both_feasible <= len(all_rows)
    return dict(support=support, ledger=ledger, by_group=by_group, impossible=impossible,
                both_impossible=both, both_feasible=both_feasible, uniform_impossible=uniform_impossible,
                effect=effect)


def evaluate(raw, links, split, folds, audit, budget, checkpoint, owned, proof_sink):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    views, inputs = {}, {}
    for view, src in entries.items():
        pairs = context.link_rows(src, links[view], owned, view)
        chains = canonical_runs(pairs, audit)
        groups = {src[a]["group"] for a, _ in pairs}
        support = dict(lines=len(src), links=len(pairs), groups=len(groups), chains=len(chains),
                       link_sha=sha256(encode(sorted(pairs))).hexdigest(),
                       passes=len(pairs) >= 100 and len(groups) >= 25)
        if not owned:
            assert len(groups) == {"ZL_EVA":35, "IT_EVA":43}[view]
        views[view] = dict(support=support)
        inputs[view] = chains
        checkpoint(dict(view=view, stage="CHAIN_SUPPORT", **support))
    output = dict(outcome="UNASSESSABLE", views=views, source_policy_counts=policy, protected_access=False)
    if not all(v["support"]["passes"] for v in views.values()):
        return output
    for index, (view, src) in enumerate(entries.items()):
        by_group = defaultdict(list)
        for chain in inputs[view]:
            rows = [src[x] for x in chain]
            group = rows[0]["group"]
            assert all((r["group"],r["page"]) == (group,rows[0]["page"]) for r in rows)
            by_group[group].append((chain, rows))
        ledger = {}
        for group, items in sorted(by_group.items()):
            ledger[group] = []
            for chain, rows in items:
                budget()
                ledger[group].append(dict(chain=chain, representations={
                    rep:panel(group, view, chain, rows, rep, proof_sink, audit, budget)
                    for rep in REPRESENTATIONS}))
            checkpoint(dict(view=view, stage="WIDTH_CERTIFICATES", group=group, chains=len(items)))
        views[view] = describe(ledger, views[view]["support"], 2015000+100*index, audit)
    recurrent = [v for v, p in views.items() if p["effect"]["positive"]]
    if recurrent:
        output["outcome"] = "BOTH_RECURRENT" if len(recurrent) == len(views) else recurrent[0]+"_RECURRENT"
    else:
        output["outcome"] = "OPEN" if any(v["both_impossible"] for v in views.values()) else "ZERO_JOINT_IN_SCOPE"
    return output


def direct_widths(fit, overflow):
    deltas = [(b[0]-a[0], b[1]-a[1]) for a in fit for b in overflow]
    candidates = [F(0), F(1)]
    for (a,b), (c,d) in combinations(deltas,2):
        denom = a-b-c+d
        if denom:
            p = F(d-b,denom)
            if 0 < p < 1:
                candidates.append(p)
    return max(F(0), *(min(a*p+b*(1-p) for a,b in deltas) for p in candidates))


def qualify():
    def budget():
        return
    single = [([[2,1],[2,1]],[[2,2]], True),
              ([[2,1],[2,2]],[[2,2]], False),
              ([[4,0],[0,4]],[[2,1]], False),
              ([[2,1],[3,1]],[[2,2]], True),
              ([[4,0],[0,4]],[[1,4],[4,1]], True)]
    rng = Random(2015011)
    cases = single+[(rng.choices([(x,y) for x in range(1,5) for y in range(1,5)], k=3),
                     rng.choices([(x,y) for x in range(1,6) for y in range(1,6)], k=2), None)
                    for _ in range(100)]
    for lines, extended, known in cases:
        fit, overflow = [list(x) for x in lines], [list(x) for x in extended]
        want = direct_widths(fit, overflow)
        for solve in (primal_geometry, dual_geometry):
            yes, proof = solve(fit, overflow, budget)
            assert yes == (want > 0)
            assert known is None or yes == known
            confirm(fit, overflow, yes, proof)
            if yes and solve == primal_geometry:
                assert proof[-1] == want
    pairs = [("f1r.10","f1r.11"),("f1r.8","f1r.9"),("f1r.9","f1r.10"),("f1r.1","f1r.2")]
    assert canonical_runs(pairs, False) == canonical_runs(pairs, True) == [
        ["f1r.1","f1r.2"],["f1r.8","f1r.9","f1r.10","f1r.11"]]
    data = [dict(tokens=["ab","ba","cc"], units=[["A1"],["A2"],["A3"]]),
            dict(tokens=["aab","ccb","caa"], units=[["A1","A1"],["A3","A2"],["A3","A1"]])]
    for rep in REPRESENTATIONS:
        assert counts(data,rep,False) == counts(data,rep,True)


def fixture():
    for row, split, folds in attached.fixture():
        parity = attached.ordinal(row["locus_id"]) % 2
        group = int(row["folio_group"][1:])
        n = 3+6*parity if group%2 else 6
        words = ["bar"]*n
        units = [["A2","A1","Ai"] for _ in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row|dict(tokens=words,units=units,spans=spans), split, folds


def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=600:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (
             ROOT/out/f'{phase}_proofs.jsonl').open('xb') as proofs:
            names = ('E008_TRAIN_DERIVED',*LINKS)
            inputs = []
            for i,(name,(path,digest)) in enumerate(zip(names,sources.items(),strict=True)):
                budget()
                journal.write(encode(dict(path=path,sha256=digest,role=name)))
                journal.flush()
                consumed.append(path)
                inputs.append(markers.edits.read_archive(path,digest,True) if i==0 else context.metadata(path,digest))
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            def proof_sink(record):
                proofs.write(encode(record))
                proofs.flush()
                assert proofs.tell()<4*1024**2
            result = evaluate(inputs[0],dict(zip(LINKS,inputs[1:],strict=True)),split,folds,
                              audit,budget,checkpoint,owned,proof_sink)
        budget()
        assert len(encode(result))<=4*1024**2
        base.write(f"{out}/{phase}_proof_receipt.json",
                   dict(proof_sha256=base.sha(f"{out}/{phase}_proofs.jsonl"), freeze=freeze))
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        native = out+'/invented.jsonl.gz'
        geometry = {view:{} for view in LINKS}
        with gzip.open(ROOT/native,'xb') as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
                if row['view'].endswith('|strict-v1'):
                    geometry[row['source']+'_EVA'][row['locus_id']] = row['folio_group']
        sources = {native:base.sha(native)}
        for view,lines in geometry.items():
            synthetic = []
            for loc,g in lines.items():
                p,n = loc.rsplit('.',1)
                next_id = p+'.'+str(int(n)+1)
                synthetic.append(dict(locus=loc,group=g,page=p,next_locus=next_id,eligible=next_id in lines))
            path = out+'/invented_'+view+'.json.gz'
            with gzip.open(ROOT/path,'xb') as stream:
                stream.write(encode(synthetic))
            sources[path] = base.sha(path)
        for audit in (False,True):
            receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert result['outcome']=='BOTH_RECURRENT'
        assert all(v['support']['passes'] and v['both_feasible'] and v['both_impossible'] for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['positive and zero strict margins', 'primal and dual exact certificates', '100 finite reference envelopes',
                'whole-chain geometry and two full-size invented phases']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and reg['source_order']==list(SOURCE)
    assert not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
