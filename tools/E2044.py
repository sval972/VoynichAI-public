"""Test whether repeats and edge relatives share a word beyond any fixed-marginal pair law."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, permutations, product
from math import prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2030 as prior, E1985 as old, E2041 as sites

geometry=prior.geometry
spans,bridge,base,page,encode=sites.spans,sites.bridge,sites.base,sites.page,sites.encode
ref,markers,roles=sites.ref,sites.markers,sites.roles
SOURCE,VIEWS,MAPS,Q=sites.SOURCE,sites.VIEWS,sites.MAPS,sites.Q
UNIT=Q**2
DEN=Q**5
MARGIN=100
OUT="results/E2044"
REG="data/metadata/E2044_registration.json"
PROTOCOL="experiments/E2044_MIXED_THREE_LINE_PROTOCOL.md"
CODE="tools/E2044.py"
HARD_SECONDS=780
EXPECTED=(dict(pairs=99015,ordered=11828640,all_equal=1116,words=3732),
          dict(pairs=730204,ordered=235244832,all_equal=11204,words=11104))



def summarize_lines(values,fixtures,audit):
    """An oriented pair must avoid both the center line and its partner line."""
    first,right,first_hits,right_hits=values
    if audit:
        totals=[sum(row.values()) for row in (right,right_hits)]
        answer=raw=0
        for line,n in fixtures.items():
            for outer,a in first.items():
                if outer!=line:
                    answer+=n*a*(totals[0]-right[line]-right[outer])
            for outer,a in first_hits.items():
                if outer!=line:
                    raw+=n*a*(totals[1]-right_hits[line]-right_hits[outer])
        return answer,raw
    pair=prior.leave_first(first,right)
    hits=prior.leave_first(first_hits,right_hits)
    return sum(n*pair(line) for line,n in fixtures.items()),sum(n*hits(line) for line,n in fixtures.items())


def empirical(target,book,adj,q,d,e_mean,g_mean,audit,budget):
    answer=raw=0
    empty=frozenset()
    by_line=defaultdict(Counter)
    for row in target:
        by_line[row.line][row.cell[1],row.word]+=1
    stock=tuple((role,w,where) for role,entries in enumerate(book) for w,where in entries.items())
    for s,centers in enumerate(book):
        for y,observed in centers.items():
            first,right,first_hits,right_hits=[Counter() for _ in range(4)]
            neighbors=adj.get(y,empty)
            if audit:
                for line,positions in by_line.items():
                    for (r,x),n in positions.items():
                        exact=int(x==y)
                        rel=int(x in neighbors)
                        first[line]+=n*(UNIT*exact-Q*(q[s][x]+q[r][y])+e_mean[r,s])
                        right[line]+=n*(UNIT*rel-Q*(d[s][x]+d[r][y])+g_mean[s,r])
                        first_hits[line]+=n*exact
                        right_hits[line]+=n*rel
            else:
                for r,x,where in stock:
                    exact=int(x==y)
                    rel=int(x in neighbors)
                    a=UNIT*exact-Q*(q[s][x]+q[r][y])+e_mean[r,s]
                    b=UNIT*rel-Q*(d[s][x]+d[r][y])+g_mean[s,r]
                    for line,n in where.items():
                        first[line]+=n*a
                        right[line]+=n*b
                        first_hits[line]+=n*exact
                        right_hits[line]+=n*rel
            a,b=summarize_lines((first,right,first_hits,right_hits),observed,audit)
            answer+=a
            raw+=b
        budget()
    return Q*answer,raw


def projected_moments(q,adj,roles):
    words=next(iter(q.values()))
    d={r:{w:sum(q[r][z] for z in adj.get(w,())) for w in words} for r in roles}
    exact={(r,s):sum(a*q[s][w] for w,a in q[r].items()) for r in roles for s in roles}
    event={(r,s):sum(a*d[s][w] for w,a in q[r].items()) for r in roles for s in roles}
    assert all(event[r,s]==event[s,r] for r in roles for s in roles)
    return d,exact,event


def outer_kernel(q,adj,d,exact,event,r,s,t,audit):
    p=q[s]
    left=q[r]
    right=d[t]
    m,n=exact[r,s],event[s,t]
    constant=UNIT*sum(k*left[v]*right[v] for v,k in p.items())
    if not audit:
        integrated={z:sum(p[v]*left[v] for v in ns) for z,ns in adj.items()}
    empty=frozenset()

    def value(x,z):
        nearby=adj.get(z,empty)
        a,b=Q*p[x]-m,Q*d[s][z]-n
        if audit:
            baseline=constant + Q*(b*m+a*n+a*b)
            changed=-UNIT*(Q*right[x]+b)*p[x]
            changed-=UNIT*sum(p[v]*(Q*left[v]+a) for v in nearby)
            if x in nearby:
                changed+=UNIT**2*p[x]
            return baseline+changed
        common=UNIT**2*p[x] if x in nearby else 0
        return common - Q**3*(p[x]*right[x]+integrated.get(z,0)) + constant-Q*a*b
    return value


def integrate(target,sizes,book,q,adj,roles,d,e,g,audit,budget):
    total=0
    for r in roles:
        for t in roles:
            for s in roles:
                lookup=outer_kernel(q,adj,d,e,g,r,s,t,audit)
                n=sizes[s].total()
                for x,left in book[r].items():
                    for z,right in book[t].items():
                        count=geometry.weighted_projection(left,right,sizes[s],n,audit)
                        if count:
                            total+=count*lookup(x,z)
                budget()
    return total


def measure(target,sizes,book,q,adj,roles,audit,budget):
    d,e,g=projected_moments(q,adj,roles)
    used,hits=empirical(target,book,adj,q,d,e,g,audit,budget)
    center=integrate(target,sizes,book,q,adj,roles,d,e,g,audit,budget)
    return dict(raw=hits,empirical=used,projected=center,numerator=used-center)

def observe(target,donors,fit,graphs,audit,budget):
    sizes,book=geometry.index_slots(target)
    total_by_line=sum(sizes,Counter())
    pair,triple,_=old.centers(list(total_by_line.values()),list(total_by_line.values()),audit)
    n=6*triple
    all_equal=0
    for w in {w for words in book for w in words}:
        ordered=sum((words.get(w,Counter()) for words in book),Counter())
        line_values=[ordered[line] for line in total_by_line]
        _,instances,_=old.centers(line_values,list(total_by_line.values()),audit)
        all_equal+=instances
    result=dict(pairs=pair,ordered=n,all_equal=all_equal,words=len(target),donors=len(donors),
                line_count=len(total_by_line),maps={})
    if not n:
        return result
    used=[r for r,z in enumerate(sizes) if z]
    assert sum(geometry.aligned_triples(sizes[r],sizes[s],sizes[t],audit)
               for r,s,t in product(used,repeat=3))==n
    q={r:bridge.bound.fitpack.integer_law(p,audit)
       for r,p in ref.local_profiles(donors,fit,used,audit).items()}
    result["law_sha"]=sha256(encode([(r,sorted(p.items())) for r,p in sorted(q.items())])).hexdigest()
    for label,adj in graphs.items():
        measured=measure(target,sizes,book,q,adj,used,audit,budget)
        assert abs(measured["numerator"])<=8*n*DEN and 0<=measured["raw"]<=n
        result["maps"][label]=measured
    return result


def aggregate(ledger,label,seed,audit):
    groups={}
    for g,pages in ledger.items():
        parts=[p for book in pages.values() for p in book if p["ordered"]]
        if not parts:
            continue
        rows=[p["maps"][label] for p in parts]
        result=groups[g]=dict(ordered=sum(p["ordered"] for p in parts),raw=sum(x["raw"] for x in rows),
            empirical=sum(x["empirical"] for x in rows),projected=sum(x["projected"] for x in rows),
            numerator=sum(x["numerator"] for x in rows),parts=len(parts))
        assert result["empirical"]-result["projected"]==result["numerator"]
    support=dict(ordered=sum(g["ordered"] for g in groups.values()),groups=len(groups),
                 raw=sum(g["raw"] for g in groups.values()),raw_groups=sum(g["raw"]>0 for g in groups.values()))
    support["passes"]=support["ordered"]>=50000 and support["groups"]>=25 and support["raw"]>=100 and support["raw_groups"]>=15
    out=dict(support=support,groups=groups,status="UNASSESSABLE")
    if support["passes"]:
        vals={g:[F(10**6*r["numerator"],DEN*r["ordered"])]*2 for g,r in groups.items()}
        effect=roles.statistic(vals,seed,audit,MARGIN)
        out.update(effect=effect,status=sites.previous.decision(effect))
    return out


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
        ledger,fitted={},{}
        for f in sorted({folds[g] for g in pages}):
            fit=ref.hidden.WidthFit([r for g,book in pages.items() if folds[g]!=f for words in book.values() for r in words])
            words=sorted(fit.familiar)
            original,meta=bridge.graph_pair(words,canonical,alpha,audit)
            graphs={}
            edge_counts={}
            for label,unit in zip(MAPS,(typed,canonical),strict=True):
                graph=spans.new_graph(original[label],words,unit,audit,budget)
                by_site=sites.partition(graph,unit,audit)
                adj=defaultdict(set)
                for es in by_site.edges[:2]:
                    for x,y in es:
                        adj[x].add(y)
                        adj[y].add(x)
                graphs[label]={w:frozenset(ns) for w,ns in adj.items()}
                edge_counts[label]=list(map(len,by_site.edges))
            fitted[str(f)]=meta|dict(edges=edge_counts)
            checkpoint(dict(stage="MIXED_MOMENT_GRAPHS",view=v,fold=f,types=len(words)))
            for g,book in sorted(pages.items()):
                if folds[g]!=f:
                    continue
                dest=ledger[g]={}
                for p,row in book.items():
                    halves=ref.parity.divide(row,audit)
                    fam=[sites.previous.admit(side,fit,False) for side in halves]
                    dest[p]=[observe(side,fam[1-i],fit,graphs,audit,budget) for i,side in enumerate(fam)]
                    budget()
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,fold=f,pages=len(book)))
        panels={m:aggregate(ledger,m,2044000+100*vi+10*j,audit) for j,m in enumerate(MAPS)}
        parts=[p for book in ledger.values() for frames in book.values() for p in frames]
        anchors={key:sum(p[key] for p in parts) for key in ("pairs","ordered","all_equal","words")}
        if not owned:
            assert anchors==EXPECTED[vi] and all(p["support"]["groups"]==(28,38)[vi] for p in panels.values())
        output[v]=dict(ledger=ledger,panels=panels,fits=fitted,anchors=anchors)
    states=[p["status"] for v in output.values() for p in v["panels"].values()]
    if all(x in ("POSITIVE","NEGATIVE") for x in states):
        outcome="DISJOINT_EXCLUDED"
    elif all(x=="EQUIVALENT" for x in states):
        outcome="EQUIVALENT"
    elif "UNASSESSABLE" in states:
        outcome="UNASSESSABLE"
    else:
        outcome="OPEN"
    return dict(outcome=outcome,views=output,source_policy_counts=policy,protected_access=False)

def direct_kernel(q,adj,d,e,g,r,s,t,x,y,z):
    h=UNIT*int(x==y)-Q*(q[s][x]+q[r][y])+e[r,s]
    k=UNIT*int(z in adj.get(y,()))-Q*(d[t][y]+d[s][z])+g[s,t]
    return h*k


def qualify():
    forms=("ay","cby","qzz","ra")
    adj={"ay":frozenset(("cby",)), "cby":frozenset(("ay",))}
    q={r:{w:Q*n//16 for w,n in zip(forms,counts,strict=True)}
       for r,counts in enumerate(((4,4,4,4),(2,6,3,5),(3,5,6,2)))}
    who=(0,1,2)
    d,e,g=projected_moments(q,adj,who)
    rows=[r for i,line in enumerate((("ay","cby","qzz","ra"),("cby","ay","ra","ay"),("ay","ay","cby","qzz"),
                                    ("ra","qzz","ay","cby")),1) for r in ref.half.span(f"toy.{i}",line)]
    measured=[]
    slots,word_counts=geometry.index_slots(rows)
    raw=direct_value=projected=0
    for a,b,c in permutations(rows,3):
        if len({a.line,b.line,c.line})!=3:
            continue
        r,s,t=(z.cell[1] for z in (a,b,c))
        x,y,z=(i.word for i in (a,b,c))
        empirical=Q*direct_kernel(q,adj,d,e,g,r,s,t,x,y,z)
        expected=sum(n*direct_kernel(q,adj,d,e,g,r,s,t,x,v,z) for v,n in q[s].items())
        direct_value+=empirical
        projected+=expected
        raw+=int(x==y and z in adj.get(y,()))
    assert raw>0
    reference=dict(raw=raw,empirical=direct_value,projected=projected,numerator=direct_value-projected)
    for audit in (False,True):
        answer=measure(rows,slots,word_counts,q,adj,who,audit,lambda:None)
        assert answer==reference
        assert aggregate({},"TYPED",2044000,audit)["status"]=="UNASSESSABLE"
    values={}
    for x,y,z in product(forms,repeat=3):
        empirical=Q*direct_kernel(q,adj,d,e,g,0,1,2,x,y,z)
        expected=sum(n*direct_kernel(q,adj,d,e,g,0,1,2,x,v,z) for v,n in q[1].items())
        values[x,y,z]=F(empirical-expected,DEN)
    direction=dict(zip(forms,(1,0,-1,0),strict=True))
    masses={r:{w:F(n,Q) for w,n in p.items()} for r,p in q.items()}
    baseline={xyz:prod(masses[i][x] for i,x in enumerate(xyz)) for xyz in values}
    assert sum(baseline.values())==1 and sum(baseline[key]*v for key,v in values.items())==0
    def same_marginals(law):
        assert sum(law.values())==1 and min(law.values())>0
        for i in who:
            for w in forms:
                assert sum(n for sample,n in law.items() if sample[i]==w)==masses[i][w]
    amount=min(baseline.values())/2
    for a,b in combinations(who,2):
        c=next(r for r in who if r not in (a,b))
        law={p:m+amount*direction[p[a]]*direction[p[b]]*masses[c][p[c]] for p,m in baseline.items()}
        same_marginals(law)
        assert law!=baseline and sum(law[p]*v for p,v in values.items())==0
    for sign in (-1,1):
        law={p:m+sign*amount*prod(direction[w] for w in p) for p,m in baseline.items()}
        same_marginals(law)
        for a,b in combinations(who,2):
            for x,y in product(forms,repeat=2):
                assert sum(n for p,n in law.items() if (p[a],p[b])==(x,y))==masses[a][x]*masses[b][y]
        effect=sum(law[p]*v for p,v in values.items())
        assert effect*sign!=0
        if sign==-1:
            reversed_=effect
        else:
            assert effect==-reversed_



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
        assert all(x["support"]["passes"] for v in result["views"].values()
                   for x in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["two exact mixed-statistic engines versus direct ordered triples",
                "three exact fixed-marginal pair-block nulls and two signed alternatives",
                "independent packed center integration and real owned receipt",
                "two complete invented paths with full support"]))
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
