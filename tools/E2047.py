"""Bound edge replacement excess outside any two recorded shorter input units."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import lcm
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2041 as sites

spans,bridge,base,page,encode=sites.spans,sites.bridge,sites.base,sites.page,sites.encode
ref,markers=sites.ref,sites.markers
SOURCE,VIEWS,MAPS,Q,AREA=sites.SOURCE,sites.VIEWS,sites.MAPS,sites.Q,sites.AREA
OUT="results/E2047"
REG="data/metadata/E2047_registration.json"
PROTOCOL="experiments/E2047_FIXED_MARKER_INVENTORY_PROTOCOL.md"
CODE="tools/E2047.py"
HARD_SECONDS=540
EDGE_ANCHOR=((614,864),(4144,5644))
LIFT_ANCHOR=((13.2739556655,16.7154317427),(15.5201204005,22.7641980480))



def mark_routes(graph,units):
    directed={}
    outgoing=defaultdict(dict)
    unique=[]
    for role,edges in enumerate(graph.edges[:2]):
        for a,b in edges:
            first=(a if len(units[a])<len(units[b]) else b)
            tag=units[first][0 if role==0 else -1]
            assert len(units[a])!=len(units[b]) and (a,b) not in directed
            directed[a,b]=directed[b,a]=tag
            outgoing[a][b]=outgoing[b][a]=tag
            unique.append((a,b,tag))
    assert len(directed)==2*len(unique)
    return directed,outgoing,unique


def opportunities(target,routes,audit):
    cells=Counter()
    observed={label:Counter() for label in MAPS}
    if audit:
        for a,b in combinations(target,2):
            r,s=a.cell[1],b.cell[1]
            if r==s or a.line==b.line:
                continue
            cells[min(r,s),max(r,s)]+=1
            for label,(graph,_,_) in routes.items():
                tag=graph.get((a.word,b.word))
                if tag is not None:
                    observed[label][tag]+=1
    else:
        by_line=defaultdict(Counter)
        for a in target:
            by_line[a.line][a.cell[1],a.word]+=1
        for a,b in combinations(by_line.values(),2):
            for (r,x),n in a.items():
                for (s,y),m in b.items():
                    if r==s:
                        continue
                    cells[min(r,s),max(r,s)]+=n*m
                    for label,(graph,_,_) in routes.items():
                        tag=graph.get((x,y))
                        if tag is not None:
                            observed[label][tag]+=n*m
    return cells,observed


def products(counts,packed,route,audit):
    _,adj,edges=route
    out=Counter()
    for (r,s),n in counts.items():
        a,b=packed[r],packed[s]
        if audit:
            for w,q in a.items():
                for z,tag in adj.get(w,{}).items():
                    out[tag]+=n*q*b[z]
        else:
            for w,z,tag in edges:
                out[tag]+=n*(a[w]*b[z]+a[z]*b[w])
    return out


def measure(target,donors,fit,routes,audit,budget):
    centers,observed=opportunities(target,routes,audit)
    n=centers.total()
    detail=dict(pairs=n,words=len(target),donors=len(donors),maps={})
    if not n:
        return detail
    original_roles=sorted({x.cell[1] for x in target})
    packed={r:bridge.bound.fitpack.integer_law(q,audit)
            for r,q in ref.local_profiles(donors,fit,original_roles,audit).items()}
    detail["law_sha"]=sha256(encode([(r,sorted(x.items())) for r,x in sorted(packed.items())])).hexdigest()
    for label,route in routes.items():
        iid=products(centers,packed,route,audit)
        cases=observed[label]
        assert cases.keys()<=iid.keys()
        assert sum(iid.values())<=n*AREA and cases.total()<=n
        detail["maps"][label]={s:[cases[s],iid[s]] for s in sorted(iid)}
        budget()
    return detail


def worst_scope(groups,tags,audit):
    # Worst-case support after excusing any inventory of at most two labels.
    # Padding with two labels that never occur includes smaller inventories.
    slots=[*tags,None,""]
    assert None not in tags and "" not in tags
    rows=[{k:n for k,(n,_) in b["items"].items() if n} for b in groups.values()]
    total=sum(sum(r.values()) for r in rows)
    if audit:
        cases=[]
        breadth=[]
        for a,b in combinations(slots,2):
            left=[sum(n for k,n in row.items() if k not in (a,b)) for row in rows]
            cases.append(sum(left))
            breadth.append(sum(n>0 for n in left))
        return min(cases),min(breadth)
    observed=Counter()
    for row in rows:
        observed.update(row)
    smallest=total-sum(n for _,n in observed.most_common(2))
    necessary=[set(row) for row in rows if row]
    breadth=min(sum(bool(row-{a,b}) for row in necessary) for a,b in combinations(slots,2))
    return smallest,breadth


def totals_by_draw(values,weights):
    rows=[(values[g],n) for g,n in weights.items() if n]
    rank=[sum(p[j]*n for p,n in rows) for j in range(len(rows[0][0]))]
    return rank


def retained(rank,audit):
    if audit:
        choices=[0,*rank,*(a+b for a,b in combinations(rank,2))]
        remove=max(choices)
    else:
        remove=sum(sorted((n for n in rank if n>0),reverse=True)[:2])
    return sum(rank)-remove


def required(rank,denominator):
    balance=sum(rank)
    needed=0
    for n in sorted((p for p in rank if p>0),reverse=True):
        if 1000*balance<=denominator:
            break
        balance-=n
        needed+=1
    assert 1000*balance<=denominator
    return needed


def inference(groups,tags,seed,audit):
    # Merge fixed group rate denominators before optimizing any inventory.
    n=len(groups)
    common=lcm(*(r["pairs"] for r in groups.values()))
    scale=AREA*common
    values={g:[(r["items"].get(s,[0,0])[0]*AREA-r["items"].get(s,[0,0])[1])*(common//r["pairs"])
               for s in tags] for g,r in groups.items()}
    names=sorted(groups)
    roster=Counter(names)
    original=totals_by_draw(values,roster)
    full=F(1000*retained(original,audit),scale*n)
    minima=[required(original,scale*n)]
    deletion=[]
    for g in names:
        keep=roster.copy()
        del keep[g]
        cols=totals_by_draw(values,keep)
        deletion.append(F(1000*retained(cols,audit),scale*(n-1)))
        minima.append(required(cols,scale*(n-1)))
    rng=Random(seed)
    samples=[]
    for _ in range(2000):
        draw=Counter(names[int(rng.random()*n)] for _ in names)
        columns=totals_by_draw(values,draw)
        samples.append(retained(columns,audit))
    samples.sort()
    lower,upper=[F(1000*samples[i],scale*n) for i in (50,1949)]
    status="POSITIVE" if full>1 and min(deletion)>1 and lower>0 else "OPEN"
    ranks=[(tag,F(1000*e,scale*n)) for tag,e in zip(tags,original,strict=True)]
    favor=sorted((x for x in ranks if x[1]>0),key=lambda t:(-t[1],t[0]))[:2]
    return dict(status=status,mean=float(full),range=[float(lower),float(upper)],
                deletion=[float(min(deletion)),float(max(deletion))],
                least_budget=minima[0],budget_deletions=[min(minima[1:]),max(minima[1:])],
                favorable=[[tag,float(value)] for tag,value in favor],
                whole=float(F(1000*sum(original),scale*n)),
                signed_by_unit={s:float(e) for s,e in ranks})



def assess(ledger,m,seed,audit):
    groups={}
    tags=set()
    for g,book in ledger.items():
        ps=[p for parts in book.values() for p in parts if p["pairs"]]
        if not ps:
            continue
        items=defaultdict(lambda:[0,0])
        n=sum(p["pairs"] for p in ps)
        for p in ps:
            for k,(c,e) in p["maps"][m].items():
                items[k][0]+=c
                items[k][1]+=e
        tags.update(items)
        groups[g]=dict(pairs=n,parts=len(ps),words=sum(p["words"] for p in ps),items=dict(items))
    tags=sorted(tags)
    cases,breadth=worst_scope(groups,tags,audit)
    support=dict(pairs=sum(v["pairs"] for v in groups.values()),groups=len(groups),units=len(tags),
        events=sum(q[0] for r in groups.values() for q in r["items"].values()),
        remaining_cases=cases,remaining_groups=breadth)
    support["passes"]=support["pairs"]>=5000 and len(groups)>=25 and cases>=50 and breadth>=15
    result=dict(support=support,groups=groups,status="UNASSESSABLE")
    if support["passes"]:
        pred=inference(groups,tags,seed,audit)
        result.update(effect=pred,status=pred["status"])
    return result


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    output={}
    for vi,v in enumerate(VIEWS):
        canonical,inverse={},{}
        pages=defaultdict(lambda:defaultdict(list))
        for locus,row in sorted(entries[v].items()):
            bridge.remember(zip(row["tokens"],row["units"],strict=True),canonical,inverse)
            pages[row["group"]][row["page"]].extend(ref.half.span(locus,row["tokens"]))
        typed={w:tuple(w) for w in canonical}
        alpha={s:chr(0xe000+i) for i,s in enumerate(sorted({u for w in canonical.values() for u in w}))}
        fitted,ledger={},{}
        for f in sorted({folds[g] for g in pages}):
            fit=ref.hidden.WidthFit([r for g,b in pages.items() if folds[g]!=f for words in b.values() for r in words])
            words=sorted(fit.familiar)
            original,meta=bridge.graph_pair(words,canonical,alpha,audit)
            routes={}
            partitions={}
            for m,units in zip(MAPS,(typed,canonical),strict=True):
                literal=spans.new_graph(original[m],words,units,audit,budget)
                by_site=sites.partition(literal,units,audit)
                routes[m]=mark_routes(by_site,units)
                partitions[m]=list(map(len,by_site.edges))
            fitted[str(f)]=meta|dict(edges=partitions)
            checkpoint(dict(stage="INPUT_MARK_GRAPHS",view=v,fold=f,types=len(words)))
            for g,book in sorted(pages.items()):
                if folds[g]!=f:
                    continue
                dest=ledger[g]={}
                for p,row in book.items():
                    split_=ref.parity.divide(row,audit)
                    fam=[sites.previous.admit(side,fit,False) for side in split_]
                    dest[p]=[measure(part,fam[1-i],fit,routes,audit,budget) for i,part in enumerate(fam)]
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,fold=f,pages=len(book)))
        panels={}
        for i,m in enumerate(MAPS):
            row=panels[m]=assess(ledger,m,2047000+100*vi+10*i,audit)
            if not owned:
                assert row["support"]["pairs"]==sites.ANCHOR[vi][i][0]
                assert row["support"]["events"]==EDGE_ANCHOR[vi][i]
                if "effect" in row:
                    assert abs(row["effect"]["whole"]-LIFT_ANCHOR[vi][i])<1e-8
        output[v]=dict(ledger=ledger,panels=panels,fits=fitted)
    states=[p["status"] for view in output.values() for p in view["panels"].values()]
    outcome=("TWO_MARKS_EXCLUDED" if all(x=="POSITIVE" for x in states) else
             "UNASSESSABLE" if "UNASSESSABLE" in states else "OPEN")
    return dict(outcome=outcome,views=output,source_policy_counts=policy,protected_access=False)

def possible_keys(text,which,allowed):
    active=[]
    site=text[0 if which==0 else -1]
    for n in (1,2):
        if n<len(text) and (n==2 or site in allowed):
            active.append(("CUT",text[n:] if which==0 else text[:-n]))
    return set(active or [("WHOLE",text)])


def qualify():
    relationship=([("ay","cby"),("dz","efz")],[("pa","pcb"),("rx","rzd")],[])
    units={w:tuple(w) for edges in relationship for pair in edges for w in pair}
    graph=bridge.graph_from(relationship)
    route=mark_routes(graph,units)
    assert route[0]["ay","cby"]=="a" and route[0]["pa","pcb"]=="a"
    assert route[0]["rx","rzd"]=="x" and route[0]["dz","efz"]=="d"
    for loc,edges in enumerate(relationship[:2]):
        for a,b in edges:
            removed=route[0][a,b]
            for where in (0,1):
                for allowed in (set(),{removed},{"a","d","x"}):
                    shared=possible_keys(a,where,allowed)&possible_keys(b,where,allowed)
                    assert bool(shared)==(where==loc and removed in allowed)
    target=[r for i,ws in enumerate((("ay","pa","rx"),("cby","pcb","rzd"),("dz","pa","cby")),1)
            for r in ref.half.span(f"toy.{i}",ws)]
    variants={name:route for name in MAPS}
    x=opportunities(target,variants,False)
    assert x==opportunities(target,variants,True)
    q={r:{w:Q//len(units) for w in units} for r in (0,1,2)}
    assert all(sum(v.values())==Q for v in q.values())
    expectations=[products(x[0],q,route,audit) for audit in (False,True)]
    assert expectations[0]==expectations[1]
    assert expectations[0]["a"]==x[0].total()*4*(Q//len(units))**2
    cells=dict(a=[5,0],b=[4,0],c=[3,0],d=[2,0],e=[1,0])
    def part(result):
        return dict(pairs=1000,words=15,donors=10,maps={m:result for m in MAPS})
    board={str(i):{"p":[part(cells)]} for i in range(30)}
    for audit in (False,True):
        full=assess(board,"TYPED",2047000,audit)
        assert full["status"]=="POSITIVE" and full["effect"]["mean"]==6
        assert full["effect"]["least_budget"]==4
        assert full["support"]["remaining_cases"]==180 and full["support"]["remaining_groups"]==30
        concentrated={str(i):{"p":[part(dict(a=[12,0],b=[12,0],c=[10,10*AREA]))]}
                      for i in range(30)}
        no=assess(concentrated,"TYPED",2047000,audit)
        assert no["status"]=="OPEN" and no["effect"]["mean"]==0
        assert assess({},"TYPED",2047000,audit)["status"]=="UNASSESSABLE"



def verify_producer_receipt(out, freeze, expected_path):
    receipt = base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"] == freeze and receipt["status"] == "COMPLETE"
    assert receipt["sources_consumed"] == [expected_path]
    assert not (ROOT / out / "producer_original_failure.json").exists()


def run_once(path, digest, split, folds, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 764 * 1024**2 or time.monotonic() - start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT / out / f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json", dict(
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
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
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for r,split,folds in sites.fixture():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(x["support"]["events"]>=50 for v in result["views"].values()
                   for x in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["literal shorter-unit partition, independently counted targets and products",
                "off-list key supports and known concentrated/distributed inventories",
                "enclosing curve, breadth gates, real owned receipt and both invented paths"]))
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
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
