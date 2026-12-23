"""Bound replacement-only recurrence with exact isolated spelling couplings."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1983 as bounds, E1988 as placement, E2028 as spans

bridge, base, page, encode = spans.bridge, spans.base, spans.page, spans.encode
ref, markers, roles = spans.ref, spans.markers, spans.roles
SOURCE, VIEWS, Q, MAPS = spans.SOURCE, spans.VIEWS, spans.Q, spans.MAPS
AREA = Q*Q
OUT = "results/E2029"
REG = "data/metadata/E2029_registration.json"
PROTOCOL = "experiments/E2029_REPLACEMENT_ONLY_CAPACITY_PROTOCOL.md"
CODE = "tools/E2029.py"
HARD_SECONDS = 600
RATES = ("ADD_CEILING","CONSTRUCTED","ISOLATED_CEILING")


def event_amount(a, b, adjacent, edges, audit):
    if audit:
        return sum(n * sum(b[y] for y in adjacent.get(x, ())) for x,n in a.items())
    return sum(a[x]*b[y] for x,y in edges)


def coupled_event(a, b, graph, audit, iid):
    adjacent = graph.neighbors[-1]
    undirected = graph.edges[-1]
    cover_a = sum(min(p, sum(b[y] for y in adjacent.get(x, ()))) for x,p in a.items())
    cover_b = sum(min(p, sum(a[x] for x in adjacent.get(y, ()))) for y,p in b.items())
    upper = min(cover_a, cover_b)*Q
    if audit:
        directed = [(x,y) for x in sorted(a) for y in adjacent.get(x, ())]
    else:
        directed = [*undirected, *((b,a) for a,b in undirected)]
    assert len(directed) == 2*len(undirected)
    if not directed:
        assert not upper and not iid
        return Fraction(0), 0, 0
    list_ = sorted(directed, key=lambda t:(-min(a[t[0]], b[t[1]]), *t))
    left, right = dict(a), dict(b)
    allocated = 0
    for x,y in list_:
        amount = min(left[x], right[y])
        left[x] -= amount
        right[y] -= amount
        allocated += amount
    remaining = Q-allocated
    assert sum(left.values()) == sum(right.values()) == remaining
    assert min(left.values())>=0 and min(right.values())>=0 and 0<=allocated<=min(cover_a,cover_b)
    if audit:
        # A greedy fill leaves no admissible directed cell with slack on both sides.
        assert not any(left[x] and right[y] for x,y in directed)
    if remaining:
        # Work in q-product units. The residual product has total remaining/Q.
        value = allocated*Q + Fraction(Q*event_amount(left,right,adjacent,directed,audit), remaining)
    else:
        value = Fraction(AREA)
    feasible=max(Fraction(iid),value)
    assert 0<=iid<=feasible<=upper<=AREA
    return feasible, upper, allocated


def ceiling(limit, cells, audit):
    weights = [(cell["upper"]-cell["independent"][-1],cell["cell_link_cap"]) for cell in cells]
    if audit:
        return sum(sorted((value for value,n in weights for _ in range(n)),reverse=True)[:limit])
    total = 0
    for value, count in sorted(weights,reverse=True):
        n = min(limit,count)
        total += n*value
        limit -= n
    return total


def part(target, donors, fit, graphs, audit, budget):
    observations = {m: spans.cross_counts(target,graph,audit) for m,graph in graphs.items()}
    n = sum(c[0] for c in observations[MAPS[0]].values())
    limits = dict(familiar=len(target), pairs=n, forms={},
                  target_sha=sha256(encode([(x.line,x.index,x.cell[1]) for x in target])).hexdigest())
    if not n:
        assert not observations[MAPS[1]]
        return limits
    assert {k:v[:2] for k,v in observations[MAPS[0]].items()} == {
            k:v[:2] for k,v in observations[MAPS[1]].items()}
    role_stock = Counter(x.cell[1] for x in target)
    line_stock = Counter(x.line for x in target)
    max_links = min(bounds.max_pairs(role_stock.values(),audit),bounds.max_pairs(line_stock.values(),audit))
    matches = placement.placement(target)
    matched = Counter((a.cell[1],b.cell[1]) for a,b in matches)
    assert len(matches)<=max_links and set(matched)<=observations[MAPS[0]].keys()
    limits.update(max_links=max_links, matched=len(matches),
                  matched_sha=sha256(encode([(a.line,a.index,b.line,b.index) for a,b in matches])).hexdigest())
    q = ref.local_profiles(donors,fit,sorted(role_stock),audit)
    packed = {r:bridge.bound.fitpack.integer_law(prob,audit) for r,prob in q.items()}
    limits["marginal_sha"] = sha256(encode([(r,sorted(q.items())) for r,q in sorted(packed.items())])).hexdigest()
    for m, graph in graphs.items():
        cells = []
        for (a,b), (opportunities,*obs) in observations[m].items():
            iid = bridge.reference.event_masses(packed[a],packed[b],graph,audit)
            actual, high, allocated = coupled_event(packed[a],packed[b],graph,audit,iid[-1])
            cell_links = min(role_stock[a],role_stock[b],opportunities)
            links = matched[a,b]
            assert links<=cell_links
            cells.append(dict(roles=[a,b], pairs=opportunities, observed=obs, independent=iid, matched=links,
                              greedy=str(actual), upper=high, allocated=allocated, cell_link_cap=cell_links))
        base_iid = sum(c["pairs"]*c["independent"][-1] for c in cells)
        achieved = sum(c["matched"]*(Fraction(c["greedy"])-c["independent"][-1]) for c in cells)
        optimistic = ceiling(max_links,cells,audit)
        assert 0<=achieved<=optimistic<=n*AREA-base_iid
        limits["forms"][m] = dict(cells=cells, counts=[sum(c["observed"][j] for c in cells) for j in range(4)],
                                  iid=base_iid, constructive=str(achieved), optimistic=optimistic)
        budget()
    return limits

def group_stats(parts, model):
    active = [x for x in parts if x["pairs"]]
    if not active:
        return None
    forms = [x["forms"][model] for x in active]
    return dict(pairs=sum(r["pairs"] for r in active), slots=sum(r["familiar"] for r in active),
                parts=len(active), matched=sum(r["matched"] for r in active),
                max_links=sum(r["max_links"] for r in active),
                counts=[sum(r["counts"][j] for r in forms) for j in range(4)],
                iid=sum(r["iid"] for r in forms), uplift=str(sum(Fraction(r["constructive"]) for r in forms)),
                upper=sum(r["optimistic"] for r in forms))


def mix_interval(initial, lift):
    if lift == 0:
        return (Fraction(0),Fraction(1)) if abs(initial)<=1 else None
    lo = max(Fraction(0),(initial-1)/lift)
    hi = min(Fraction(1),(initial+1)/lift)
    return (lo,hi) if lo<=hi else None


def encode_interval(interval):
    return None if interval is None else [str(q) for q in interval]


def panel(ledger, model, seed, audit):
    groups = {}
    for g, pages in ledger.items():
        row = group_stats([p for page in pages.values() for p in page["parts"]], model)
        if row:
            groups[g] = row
    stats = list(groups.values())
    support = {k:sum(r[k] for r in stats) for k in ("pairs","slots","parts","matched","max_links")}
    support.update(groups=len(stats),replacement_events=sum(r["counts"][-1] for r in stats),
                   replacement_groups=sum(r["counts"][-1]>0 for r in stats))
    support["passes"] = (support["pairs"]>=5000 and support["groups"]>=25 and
                         support["replacement_events"]>=50 and support["replacement_groups"]>=15)
    out = dict(support=support,groups=groups,decision="UNASSESSABLE")
    if not support["passes"]:
        return out
    added = {}
    results = {q:{} for q in RATES}
    for g,r in groups.items():
        magnify = Fraction(1000,AREA*r["pairs"])
        raw = r["counts"][-1]*AREA-r["iid"]
        u = Fraction(r["uplift"])
        imputed = (raw, raw-u, raw-r["upper"])
        for k, value in zip(RATES,imputed,strict=True):
            z=value*magnify
            results[k][g] = [z,z]
        added[g] = u*magnify
    effects = {k: roles.statistic(v,seed+i,audit,1) for i,(k,v) in enumerate(results.items())}
    diff = {g:r[0] for g,r in results["ADD_CEILING"].items()}
    n = len(groups)
    total_gap = sum(diff.values())
    total_lift = sum(added.values())
    full = mix_interval(total_gap/n,total_lift/n)
    omitted = {g:mix_interval((total_gap-diff[g])/(n-1),(total_lift-added[g])/(n-1)) for g in groups}
    candidates = [full,*omitted.values()]
    shared = None
    if all(p is not None for p in candidates):
        lo = max(p[0] for p in candidates)
        hi = min(p[1] for p in candidates)
        if lo<=hi:
            shared = (lo,hi)
    decision = ("ISOLATED_EXCLUDED" if effects["ISOLATED_CEILING"]["positive"] else
                "ADD_EXCLUDED_CONSTRUCTIBLE" if effects["ADD_CEILING"]["positive"] and shared is not None else
                "ADD_EXCLUDED" if effects["ADD_CEILING"]["positive"] else "OPEN")
    return out | dict(decision=decision,effects=effects,mixing={g:encode_interval(a) for g,a in omitted.items()},
                      full_mixing=encode_interval(full),common_mixing=encode_interval(shared))


def evaluate(raw, split, fold_of, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw,split,fold_of,audit,budget,owned)
    views={}
    for vi,view in enumerate(VIEWS):
        canonical,inverse={},{}
        pages=defaultdict(lambda:defaultdict(list))
        for locus,row in sorted(entries[view].items()):
            bridge.remember(zip(row["tokens"],row["units"],strict=True),canonical,inverse)
            pages[row["group"]][row["page"]].extend(ref.half.span(locus,row["tokens"]))
        literal={w:tuple(w) for w in canonical}
        alphabet={c:chr(0xe000+i) for i,c in enumerate(sorted({a for w in canonical.values() for a in w}))}
        ledger, fits = {}, {}
        for f in sorted({fold_of[g] for g in pages}):
            fit=ref.hidden.WidthFit([x for g,p in pages.items() if fold_of[g]!=f
                                    for rows in p.values() for x in rows])
            words=sorted(fit.familiar)
            old, meta=bridge.graph_pair(words,canonical,alphabet,audit)
            graph={m:spans.new_graph(old[m],words,units,audit,budget)
                   for m,units in zip(MAPS,(literal,canonical),strict=True)}
            fits[str(f)]=meta|dict(replacement_edges={m:len(g.edges[-1]) for m,g in graph.items()})
            checkpoint(dict(view=view,stage="FROZEN_FOLD_GRAPHS",fold=f,types=len(words)))
            for g,data in sorted(pages.items()):
                if fold_of[g]!=f:
                    continue
                output=ledger[g]={}
                for pid,rows in data.items():
                    halves=ref.parity.divide(rows,audit)
                    elig=[[x for x in sides if x.word in fit.familiar] for sides in halves] if halves else []
                    output[pid]=dict(original_slots=len(rows),parts=[
                        part(x,elig[1-i],fit,graph,audit,budget) for i,x in enumerate(elig)
                    ])
                checkpoint(dict(view=view,stage="GROUP_COMPLETE",group=g,fold=f,pages=len(data)))
        comparisons={m:panel(ledger,m,2029000+100*vi+50*j,audit) for j,m in enumerate(MAPS)}
        dimensions=[tuple(x["support"][k] for k in ("groups","pairs","parts","slots","matched"))
                    for x in comparisons.values()]
        assert dimensions[0]==dimensions[1]
        if not owned:
            assert dimensions[0]=={"ZL_EVA":(30,30633,99,3725,716),"IT_EVA":(42,220169,150,11085,2086)}[view]
        views[view]=dict(ledger=ledger,panels=comparisons,fits=fits,
                         mapping_sha=sha256(encode(sorted(canonical.items()))).hexdigest())
    records=[x for r in views.values() for x in r["panels"].values()]
    outcome=("UNASSESSABLE" if not all(x["support"]["passes"] for x in records) else
             "ISOLATED_EXCLUDED" if all(x["effects"]["ISOLATED_CEILING"]["positive"] for x in records) else
             "ADD_EXCLUDED_WITH_CONSTRUCTIVE_CAPACITY" if all(x["decision"]=="ADD_EXCLUDED_CONSTRUCTIBLE" for x in records) else
             "ADD_EXCLUDED_UNRESOLVED_ISOLATION" if all(x["effects"]["ADD_CEILING"]["positive"] for x in records) else "OPEN")
    return dict(outcome=outcome,views=views,source_policy_counts=policy,protected_access=False)

def qualify():
    names=("ay","cby")
    table={p:tuple(p) for p in names}
    graph=spans.new_graph(ref.Graph(names,False),names,table,False,lambda:None)
    assert tuple(graph.edges[-1])==(("ay","cby"),)
    a={names[0]:3*Q//5,names[1]:2*Q//5}
    true=max(Fraction(6,5)-2*Fraction(j,10) for j in range(2,7))
    assert true==Fraction(4,5)
    iid=bridge.reference.event_masses(a,a,graph,False)[-1]
    assert iid==12*AREA//25
    for audit in (False,True):
        got,upper,allocation=coupled_event(a,a,graph,audit,iid)
        assert got==Fraction(AREA*4,5) and upper==got and allocation==4*Q//5
        absent=bridge.graph_from(((),(),()))
        assert coupled_event(a,a,absent,audit,0)==(0,0,0)
        weights=[dict(upper=8,independent=[2],cell_link_cap=2),
                 dict(upper=6,independent=[1],cell_link_cap=3)]
        assert ceiling(3,weights,audit)==17
        for count,expect in ((8,"ADD_EXCLUDED_CONSTRUCTIBLE"),(17,"ISOLATED_EXCLUDED"),(0,"UNASSESSABLE")):
            form=dict(counts=[0,0,0,count],iid=4*AREA,constructive=str(5*AREA),optimistic=12*AREA)
            part_=dict(pairs=200,familiar=20,matched=10,max_links=10,forms={"TYPED":form})
            led={f"owned-{i}":{"p":{"parts":[part_]}} for i in range(30)}
            selected=panel(led,"TYPED",2029000,audit)
            assert selected["decision"]==expect
            if count==8:
                assert selected["common_mixing"]==["19/25","21/25"]


def run_once(path, digest, split, folds, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 768 * 1024**2 or time.monotonic() - start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT / out / f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json", dict(
                path=path, sha256=digest, role="DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path, digest, True)
            result = evaluate(raw, split, folds, audit, budget, checkpoint, owned)
        budget()
        assert len(encode(result)) < 4 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise




def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        path=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/path,"xb") as file:
            for r,split,folds in spans.fixture():
                file.write(encode(r))
        for audit in (False,True):
            receipt=run_once(path,base.sha(path),split,folds,out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(p["support"]["passes"] for v in result["views"].values() for p in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["replacement-only graph and no eligible graph", "exact finite transport",
                "greedy optimistic cap and physical matching", "constructible and excessive toy deficits",
                "both full invented phases"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:] == ["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze = sys.argv[sys.argv.index("--freeze-commit") + 1]
    reg = base.load(REG)
    assert reg["source"] == SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"] == "PASS"
    assert len(freeze) == 40 and subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == freeze
    for p in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(["git", "show", f"{freeze}:{p}"], cwd=ROOT)).hexdigest() == base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS", json.dumps(dict(phase_started=False)))
        return
    split, folds = markers.aligned.edit.coverage.setup.layout_metadata()
    r = run_once(*next(iter(SOURCE.items())), split, folds, OUT, "--audit" in sys.argv, freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
