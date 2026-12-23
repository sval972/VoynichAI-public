"""Check joint edge replacement and exact recurrence at identical word marginals."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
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
from tools import E2042 as edge, E1988 as placement

sites,spans,bridge,base,page,encode=edge.sites,edge.spans,edge.bridge,edge.base,edge.page,edge.encode
ref,markers=edge.ref,edge.markers
SOURCE,VIEWS,MAPS,Q,AREA=edge.SOURCE,edge.VIEWS,edge.MAPS,edge.Q,edge.AREA
OUT="results/E2043"
REG="data/metadata/E2043_registration.json"
PROTOCOL="experiments/E2043_JOINT_EDGE_EXACT_PROTOCOL.md"
CODE="tools/E2043.py"
HARD_SECONDS=1080
MODELS=("TEMPLATE","ISOLATED")
EDGE_COUNTS=((614,864),(4144,5644))
EXACT_RESIDUAL=(10.93,5.89)



def frontier(options):
    unique = {}
    for x,y in options:
        unique[x] = max(unique.get(x,y),y)
    hull = []
    for x,y in sorted(unique.items()):
        if hull and hull[-1][1]>=y:
            continue
        while len(hull)>1:
            (a,b),(c,d)=hull[-2:]
            if (d-b)*(x-c)>(y-d)*(c-a):
                break
            hull.pop()
        hull.append((x,y))
    return hull


def dual_value(weight, points, observed, lam):
    x,y=observed
    if lam==0:
        return y - sum(weight[g]*max(z[1] for z in row) for g,row in points if weight[g])
    if lam==1:
        return sum(weight[g]*min(z[0] for z in row) for g,row in points if weight[g]) - x
    n,d=lam.numerator,lam.denominator
    total=(d-n)*y - n*x
    total+=sum(weight[g]*min(n*a-(d-n)*b for a,b in row) for g,row in points if weight[g])
    return F(total,d)


def prepare(groups, mode, side):
    # Scale group-local count products to one exact integer frame.
    common = lcm(*(r["pairs"] for r in groups.values()))
    points=[]
    segments=[]
    observed={}
    ends={}
    for g,row in groups.items():
        factor=common//row["pairs"]
        observed[g]=[factor*(x*AREA-n) for x,n in zip(row["counts"],row["iid"],strict=True)]
        start_x=start_y=0
        for part in row["parts"]:
            alternatives=part[mode].values()
            # Outer gives every mode an easier target and inner a harder one.
            options=[(0,0),*((value[0][side]*factor,value[1][1-side]*factor) for value in alternatives)]
            points.append((g,options))
            hull=frontier(options)
            x,y=hull[0]
            start_x+=x
            start_y+=y
            for (a,b),(c,d) in zip(hull,hull[1:]):
                dx,dy=c-a,d-b
                assert dx>0 and dy>0
                segments.append((F(dy,dx),g,dx,dy))
        ends[g]=start_x,start_y
    segments.sort(reverse=True)
    return common,observed,ends,segments,points


def optimize(prepared, weights, audit):
    common,observed,ends,segments,points=prepared
    size=sum(weights.values())
    x0=sum(n*observed[g][0] for g,n in weights.items())
    y0=sum(n*observed[g][1] for g,n in weights.items())
    x=sum(n*ends[g][0] for g,n in weights.items())
    y=sum(n*ends[g][1] for g,n in weights.items())
    cutoff=x0+y0
    if x+y>=cutoff:
        lam=F(1)
        rho=x-x0
    else:
        for slope,g,a,b in segments:
            if not weights[g]:
                continue
            dx,dy=weights[g]*a,weights[g]*b
            gap=cutoff-x-y
            if gap<=dx+dy:
                lam=slope/(1+slope)
                rho=x-x0+F(gap*dx,dx+dy)
                break
            x+=dx
            y+=dy
        else:
            lam=F(0)
            rho=y0-y
    if audit:
        # The candidate primal path and the original hull-free dual meet exactly.
        assert rho==dual_value(weights,points,(x0,y0),lam)
    return F(1000*rho,size*common*AREA),lam


def effects(groups,model,seed,audit):
    names=sorted(groups)
    n=len(names)
    structures=[prepare(groups,model,side) for side in (0,1)]
    all_=Counter(names)
    full=[optimize(r,all_,audit) for r in structures]
    deletions=[]
    for g in names:
        keep=all_.copy()
        keep[g]=0
        deletions.append([optimize(r,keep,audit)[0] for r in structures])
    assert all(a<=b for a,b in deletions) and full[0][0]<=full[1][0]
    low=[]
    high=[]
    rng=Random(seed)
    for _ in range(2000):
        keep=Counter(names[int(rng.random()*n)] for _ in names)
        a,b=(optimize(r,keep,audit)[0] for r in structures)
        assert a<=b
        low.append(a)
        high.append(b)
    lower=sorted(low)[50]
    upper=sorted(high)[1949]
    lower_delete=min(a for a,b in deletions)
    upper_delete=max(b for a,b in deletions)
    status=("EXCLUDED" if min(full[0][0],lower_delete)>1 and lower>0 else
            "ROOM" if max(full[1][0],upper_delete)<-1 and upper<0 else "OPEN")
    return dict(status=status,
        point=[str(x) for x,l in full], full_dual=[str(l) for x,l in full],
        deletions=[str(lower_delete),str(upper_delete)], resample=[str(lower),str(upper)])

def bounds(raw):
    n,r=divmod(raw.numerator,raw.denominator)
    return [n,n+bool(r)]


def packed_shift(a,b,da,db,ha,hb,minimum,pool,scale,route,audit):
    if not scale:
        return [0,0]
    lo=hi=0
    for w,v,shared in route:
        positive,den=0,1
        for k,h in shared:
            p,q=pool*minimum[k]*h,4*da[k]*db[k]
            positive,den=positive*q+den*p,den*q
        p1,q1=ha[w]
        p2,q2=hb[v]
        negative,other=p1*p2,q1*q2
        numer=scale.numerator*a[w]*b[v]
        divisor=scale.denominator
        if audit:
            whole_plus,remain_plus=divmod(numer*positive,divisor*den)
            whole_minus,remain_minus=divmod(numer*negative,divisor*other)
            direction=remain_plus*other-remain_minus*den
            lo+=whole_plus-whole_minus-(direction<0)
            hi+=whole_plus-whole_minus+(direction>0)
        else:
            n,r=divmod((positive*other-negative*den)*numer,den*other*divisor)
            lo+=n
            hi+=n+bool(r)
    return [lo,hi]


def prepare_mode(words,units,site_graph,mode):
    plan,keys,by_site=edge.compile_mode(words,units,site_graph,mode)
    eq=[(w,w,tuple((k,h*h) for k,h in frame.items())) for w,frame in plan.items()]
    relatives=[(w,v,() if k is None else ((k,h),))
               for site in by_site[:2] for w,v,k,h in site]
    return plan,keys,(eq,relatives)


def expanded_profile(packed,p,k,audit):
    d,M,pool,H,scale,_=edge.profile(packed,p,k,audit)
    rational={r:{w:(z.numerator,z.denominator) for w,z in data.items()} for r,data in H.items()}
    return d,M,pool,rational,scale


def disjoint_pair(a,b,graph,audit,independent):
    edges=graph["directed"] if not audit else [
        (x,y) for x in a for y in graph["adjacent"].get(x,())]
    available=sorted(edges,key=lambda t:(-min(a[t[0]],b[t[1]]),*t))
    left,right=dict(a),dict(b)
    allocated=0
    for x,y in available:
        k=min(left[x],right[y])
        left[x]-=k
        right[y]-=k
        allocated+=k
    remaining=Q-allocated
    assert sum(left.values())==sum(right.values())==remaining
    assert not any(left[x] and right[y] for x,y in edges)
    if not remaining:
        return (F(-independent[0]),F(AREA-independent[1]))
    sx=sum(left[w]*right[w] for w in a)
    if audit:
        sy=sum(p*sum(right[y] for y in graph["adjacent"].get(w,())) for w,p in left.items())
    else:
        sy=sum(left[x]*right[y] for x,y in edges)
    assert sy==0
    eq=F(Q*sx,remaining)
    event=allocated*Q+F(Q*sy,remaining)
    assert 0<=eq and 0<=event and eq+event<=AREA
    return eq-independent[0],event-independent[1]


def attach_edges(site_graph):
    original=[edge for site in site_graph.edges[:2] for edge in site]
    links=defaultdict(set)
    for a,b in original:
        links[a].add(b)
        links[b].add(a)
    return dict(adjacent={a:sorted(ns) for a,ns in links.items()},
                directed=[d for a,b in original for d in ((a,b),(b,a))])


def observe(target,donors,model,site_graph,rivals,link_graph,audit,budget):
    counts={m:spans.cross_counts(target,g,audit) for m,g in site_graph.items()}
    geometry={m:{r:f[0] for r,f in count.items()} for m,count in counts.items()}
    assert geometry[MAPS[0]]==geometry[MAPS[1]]
    n=sum(geometry[MAPS[0]].values())
    part=dict(pairs=n,words=len(target),donors=len(donors),maps={})
    if not n:
        return part
    linked=Counter(tuple(sorted((x.cell[1],y.cell[1]))) for x,y in placement.placement(target))
    assert linked.keys()<=geometry[MAPS[0]].keys() and all(linked[r]<=c for r,c in geometry[MAPS[0]].items())
    part["matched"]=sum(linked.values())
    native=sorted({r.cell[1] for r in target})
    packed={r:bridge.bound.fitpack.integer_law(q,audit)
            for r,q in ref.local_profiles(donors,model,native,audit).items()}
    part["law_sha"]=sha256(encode([(r,sorted(x.items())) for r,x in sorted(packed.items())])).hexdigest()
    for m,g in site_graph.items():
        obs=[0,0]
        iid=[0,0]
        laws={mode:expanded_profile(packed,p,k,audit) for mode,(p,k,_) in rivals[m].items()}
        templates={mode:[[0,0],[0,0]] for mode in edge.MODES}
        isolated=[F(),F()]
        original=0
        for (a,b),(count,same,first,last,inside) in counts[m].items():
            qa,qb=packed[a],packed[b]
            exact,f,l,_=bridge.reference.event_masses(qa,qb,g,audit)
            independent=[exact,f+l]
            for j,c in enumerate((same,first+last)):
                iid[j]+=count*independent[j]
                obs[j]+=c
            original+=first+last+inside
            for mode,(_,_,routes) in rivals[m].items():
                d,M,pool,H,scale=laws[mode]
                for j,route in enumerate(routes):
                    a0,b0=packed_shift(qa,qb,d[a],d[b],H[a],H[b],M,pool,scale,route,audit)
                    assert a0<=b0 and b0-a0<=len(route)
                    templates[mode][j][0]+=count*a0
                    templates[mode][j][1]+=count*b0
            k=linked[a,b]
            if k:
                for j,amount in enumerate(disjoint_pair(qa,qb,link_graph[m],audit,independent)):
                    isolated[j]+=k*amount
            budget()
        part["maps"][m]=dict(counts=obs,iid=iid,original_G=original,
                             TEMPLATE=templates,ISOLATED={"PLACED":[bounds(v) for v in isolated]})
    return part


def assess(ledger,m,seed,audit):
    rows={}
    for g,book in ledger.items():
        active=[p for parts in book.values() for p in parts if p["pairs"]]
        if not active:
            continue
        maps=[p["maps"][m] for p in active]
        rows[g]=dict(pairs=sum(p["pairs"] for p in active),words=sum(p["words"] for p in active),
                     matched=sum(p["matched"] for p in active),original_G=sum(data["original_G"] for data in maps),
                     counts=[sum(data["counts"][i] for data in maps) for i in (0,1)],
                     iid=[sum(data["iid"][i] for data in maps) for i in (0,1)],parts=maps)
    supp=dict(pairs=sum(r["pairs"] for r in rows.values()),groups=len(rows),
              original_G=sum(r["original_G"] for r in rows.values()),
              matched=sum(r["matched"] for r in rows.values()),
              parts=sum(len(r["parts"]) for r in rows.values()),words=sum(r["words"] for r in rows.values()),
              events=[sum(r["counts"][i] for r in rows.values()) for i in (0,1)],
              event_groups=[sum(r["counts"][i]>0 for r in rows.values()) for i in (0,1)])
    supp["passes"]=supp["pairs"]>=5000 and supp["groups"]>=25 and min(supp["events"])>=50 and min(supp["event_groups"])>=15
    tests={family:effects(rows,family,seed,audit) if supp["passes"] else dict(status="UNASSESSABLE")
           for family in MODELS}
    obs={}
    if rows:
        obs=dict(observed=[float(sum(F(1000*r["counts"][i],r["pairs"]) for r in rows.values())/len(rows)) for i in (0,1)],
                 iid=[float(sum(F(1000*r["iid"][i],r["pairs"]*AREA) for r in rows.values())/len(rows)) for i in (0,1)])
    return dict(support=supp,tests=tests,rates=obs)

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
            model=ref.hidden.WidthFit([r for g,book in pages.items() if folds[g]!=f for words in book.values() for r in words])
            words=sorted(model.familiar)
            original,meta=bridge.graph_pair(words,canonical,alpha,audit)
            site_graph={}
            rivals={}
            link_graph={}
            for m,unit in zip(MAPS,(typed,canonical),strict=True):
                graph=spans.new_graph(original[m],words,unit,audit,budget)
                sites_by_mode=site_graph[m]=sites.partition(graph,unit,audit)
                rivals[m]={k:prepare_mode(words,unit,sites_by_mode,k) for k in edge.MODES}
                link_graph[m]=attach_edges(sites_by_mode)
            fitted[str(f)]=meta|dict(edges={m:list(map(len,g.edges)) for m,g in site_graph.items()})
            checkpoint(dict(stage="JOINT_MODEL_GRAPHS",view=v,fold=f,types=len(words)))
            for g,book in sorted(pages.items()):
                if folds[g]!=f:
                    continue
                out=ledger[g]={}
                for p,row in book.items():
                    halves=ref.parity.divide(row,audit)
                    fam=[sites.previous.admit(side,model,False) for side in halves]
                    out[p]=[observe(side,fam[1-i],model,site_graph,rivals,link_graph,audit,budget)
                            for i,side in enumerate(fam)]
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,fold=f,pages=len(book)))
        panels={}
        for i,m in enumerate(MAPS):
            checkpoint(dict(stage="JOINT_RATE_ASSESSMENT",view=v,map=m))
            row=panels[m]=assess(ledger,m,2043000+100*vi+10*i,audit)
            if not owned:
                p=row["support"]
                assert (p["pairs"],p["original_G"])==sites.ANCHOR[vi][i][:2]
                assert p["events"][1]==EDGE_COUNTS[vi][i]
                assert p["matched"]==(716,2086)[vi]
                q=row["rates"]
                assert abs(q["observed"][0]-q["iid"][0]-EXACT_RESIDUAL[vi]) < .006
        output[v]=dict(ledger=ledger,panels=panels,fits=fitted)
    all_=[r["tests"] for v in output.values() for r in v["panels"].values()]
    status={}
    for family in MODELS:
        states=[r[family]["status"] for r in all_]
        status[family]=(states[0] if all(x==states[0] for x in states) else
                        "UNASSESSABLE" if "UNASSESSABLE" in states else "OPEN")
    return dict(outcome="/".join(status[k] for k in MODELS),views=output,
                source_policy_counts=policy,protected_access=False)



def qualify():
    words=("ay","cby","pa","pcb","rax","rbcx")
    g=bridge.graph_from(([("ay","cby")],[("pa","pcb")],[("rax","rbcx")]))
    units={w:tuple(w) for w in words}
    fair={w:Q//6+int(i<Q%6) for i,w in enumerate(words)}
    counts=(1,2,3,4,5,9)
    different={w:Q*n//24 for w,n in zip(words,counts,strict=True)}
    different[words[-1]]+=Q-sum(different.values())
    assert sum(fair.values())==sum(different.values())==Q
    for mode in edge.MODES:
        p,keys,routes=prepare_mode(words,units,g,mode)
        q={0:fair,1:different}
        d,M,pool,H,scale,cap=edge.profile(q,p,keys,False)
        rational={r:{w:(z.numerator,z.denominator) for w,z in data.items()} for r,data in H.items()}
        actual=edge.direct_law(q,p,len(keys),d,M,pool,cap)
        assert all(min(row.values())>=0 and sum(row.values())==1 for v in actual.values() for row in v)
        for route in routes:
            before=sum(fair[x]*different[y] for x,y,_ in route)
            after=sum(F(n,pool)*sum(a[x]*b[y] for x,y,_ in route)
                      for n,a,b in zip(M,actual[0],actual[1],strict=True))*AREA
            cert=[packed_shift(fair,different,d[0],d[1],rational[0],rational[1],M,pool,scale,route,audit)
                  for audit in (False,True)]
            assert cert[0]==cert[1] and cert[0][0]<=after-before<=cert[0][1]
    relevant=bridge.graph_from(([("ay","cby")],[],[]))
    two={"ay":Q//2,"cby":Q//2}
    for audit in (False,True):
        assert disjoint_pair(two,two,attach_edges(relevant),audit,(AREA//2,AREA//2))==(-AREA//2,AREA//2)
    def alternatives(points):
        return {str(i):[[x*AREA,x*AREA],[y*AREA,y*AREA]] for i,(x,y) in enumerate(points)}
    def make(vectors):
        return dict(pairs=1000,counts=[2,5],iid=[0,0],parts=vectors)
    toy=make([dict(TEMPLATE=alternatives([(10,5),(4,2)]),ISOLATED=alternatives([(-2,8)]))])
    for audit in (False,True):
        weight=Counter({"g":1})
        for family,want in (("TEMPLATE",F(8,3)),("ISOLATED",F(-3))):
            for side in (0,1):
                found,l=optimize(prepare({"g":toy},family,side),weight,audit)
                assert found==want
        roster={str(i):toy for i in range(30)}
        assert effects(roster,"TEMPLATE",2043000,audit)["status"]=="EXCLUDED"
        assert effects(roster,"ISOLATED",2043000,audit)["status"]=="ROOM"
        assert {row["status"] for row in assess({},"TYPED",2043000,audit)["tests"].values()}=={"UNASSESSABLE"}
    # Vertex ties and dominated points, then changing positive and negative options.
    assert frontier([(0,0),(0,2),(1,0),(2,3),(3,7),(5,8)])==[(0,2),(3,7),(5,8)]
    rng=Random(2043999)
    for seed in range(200):
        groups={}
        for i in range(4):
            opts=alternatives([(rng.randrange(-20,21),rng.randrange(-20,21)) for _ in range(2)])
            groups[str(i)]=make([dict(TEMPLATE=opts),dict(TEMPLATE=opts)])
            groups[str(i)]["counts"]=[rng.randrange(15) for _ in range(2)]
        weights=Counter(str(rng.randrange(4)) for _ in range(6))
        common,observed,_,segments,points=spec=prepare(groups,"TEMPLATE",0)
        targets=[sum(n*observed[g][j] for g,n in weights.items()) for j in (0,1)]
        coefs={F(0),F(1),*(s/(1+s) for s,_,_,_ in segments)}
        optimum=max(dual_value(weights,points,targets,s) for s in coefs)
        value,_=optimize(spec,weights,True)
        assert value==F(1000*optimum,common*sum(weights.values())*AREA)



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
        complete=receipt,checks=["explicit full generative probabilities versus exact rounded coordinate bounds",
                "scalar feasible but dual-constrained template excluded, disjoint room",
                "primal and independent dual agree on all grouped optimizations",
                "real receipt and both full invented paths"]))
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
