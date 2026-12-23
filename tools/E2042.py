"""Bound arbitrary held-part mixtures of two fixed-marginal edge templates."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2041 as sites

spans,bridge,base,page,encode=sites.spans,sites.bridge,sites.base,sites.page,sites.encode
ref,markers,roles=sites.ref,sites.markers,sites.roles
SOURCE,VIEWS,MAPS,Q,AREA=sites.SOURCE,sites.VIEWS,sites.MAPS,sites.Q,sites.AREA
OUT="results/E2042"
REG="data/metadata/E2042_registration.json"
PROTOCOL="experiments/E2042_MIXED_EDGE_CAPACITY_PROTOCOL.md"
CODE="tools/E2042.py"
HARD_SECONDS=960
MODES=("FIRST","LAST")
LOCATIONS=sites.SITES


def options(words, units, mode):
    plan={}
    keys={}
    for w in words:
        seq=units[w]
        projected=[("CUT",seq[n:]) if mode=="FIRST" else ("CUT",seq[:-n])
                   for n in (1,2) if n<len(seq)]
        if not projected:
            projected=[("WHOLE",seq)]
        row={keys.setdefault(k,len(keys)):2//len(projected) for k in projected}
        assert sum(row.values())==2
        plan[w]=row
    return plan,tuple(keys)


def compile_mode(words, units, map_graph, mode):
    allowed=LOCATIONS.index(mode)
    plan,keys=options(words,units,mode)
    partition=[]
    for i,book in enumerate(map_graph.edges):
        route=[]
        for a,b in book:
            common=plan[a].keys() & plan[b].keys()
            assert len(common)==int(i==allowed)
            k=next(iter(common),None)
            route.extend([(a,b,k,0 if k is None else plan[a][k]*plan[b][k]),
                          (b,a,k,0 if k is None else plan[a][k]*plan[b][k])])
        partition.append(route)
    return plan,keys,partition


def profile(q, plan, keys, audit):
    d={}
    for r,law in q.items():
        masses=[0]*len(keys)
        for w,stuff in plan.items():
            n=law[w]
            for k,h in stuff.items():
                masses[k]+=n*h
        assert sum(masses)==2*Q and min(masses)>0
        d[r]=masses
    M=[min(d[r][k] for r in q) for k in range(len(keys))]
    pool=sum(M)
    assert 0<pool<=2*Q and min(M)>0
    H={r:{w:sum((F(h*M[k],2*d[r][k]) for k,h in p.items()),F())
          for w,p in plan.items()} for r in q}
    assert all(0<=x<=1 for h in H.values() for x in h.values())
    if len(keys)>2:
        cutoff=max(x for table in H.values() for x in table.values())
    else:
        cutoff=max(H[r][w]-min(F(pool*p.get(k,0),2*d[r][k]) for k in range(len(keys)))
                   for r in q for w,p in plan.items())
    assert cutoff>=0
    cap=F(pool,2*Q)/cutoff if cutoff else F()
    scale=1/(cutoff*cutoff) if cutoff else F()
    if audit and cap:
        maximum=max(H[r][w] for r in q for w in plan)
        if len(keys)>2:
            assert cutoff==maximum and any(len(p)<len(keys) for p in plan.values())
        assert cap>=F(pool,2*Q)
    return d,M,pool,H,scale,cap


def contracts(q_a, q_b, d_a, d_b, h_a, h_b, m, pool, amp, route, audit):
    if not amp:
        return [0,0]
    lo=hi=0
    if audit:
        for x,y,k,w in route:
            positive=F(pool*m[k]*w,4*d_a[k]*d_b[k]) if k is not None else F()
            value=q_a[x]*q_b[y]*amp*(positive-h_a[x]*h_b[y])
            n,q=divmod(value.numerator,value.denominator)
            lo+=n
            hi+=n+bool(q)
        return [lo,hi]
    numer_amp,den_amp=amp.numerator,amp.denominator
    h0={w:(u.numerator,u.denominator) for w,u in h_a.items()}
    h1={w:(u.numerator,u.denominator) for w,u in h_b.items()}
    for x,y,k,w in route:
        a,b=h0[x]
        c,d=h1[y]
        low_n,low_d=a*c,b*d
        if k is None:
            u,v=-low_n,low_d
        else:
            pos_n,pos_d=pool*m[k]*w,4*d_a[k]*d_b[k]
            u,v=pos_n*low_d-low_n*pos_d,pos_d*low_d
        n,r=divmod(u*numer_amp*q_a[x]*q_b[y],v*den_amp)
        lo+=n
        hi+=n+bool(r)
    return [lo,hi]


def evaluate_part(target, donors, fit, site_graph, rivals, audit, budget):
    events={m:spans.cross_counts(target,g,audit) for m,g in site_graph.items()}
    n=sum(x[0] for x in events[MAPS[0]].values())
    part=dict(pairs=n,words=len(target),donors=len(donors),maps={})
    if not n:
        return part
    rset=sorted({r.cell[1] for r in target})
    packed={r:bridge.bound.fitpack.integer_law(q,audit) for r,q in
            ref.local_profiles(donors,fit,rset,audit).items()}
    part["law_sha"]=sha256(encode([(r,sorted(law.items())) for r,law in sorted(packed.items())])).hexdigest()
    for m,g in site_graph.items():
        den=sum(x[0] for x in events[m].values())
        assert den==n
        model_totals={}
        caps={}
        for mode,(plan,keys,edges) in rivals[m].items():
            d,M,pool,H,scale,cap=profile(packed,plan,keys,audit)
            out=model_totals[mode]=[[0,0] for _ in LOCATIONS]
            caps[mode]=dict(common=pool,maximum=str(cap))
            for (a,b),(count,*_) in events[m].items():
                for i,route in enumerate(edges):
                    change=contracts(packed[a],packed[b],d[a],d[b],H[a],H[b],M,pool,scale,route,audit)
                    assert change[0]<=change[1] and change[1]-change[0]<=len(route)
                    if LOCATIONS[i]!=mode:
                        assert change[1]<=0
                    for j in (0,1):
                        out[i][j]+=count*change[j]
                budget()
        base_total=[0]*len(LOCATIONS)
        obs=[0]*len(LOCATIONS)
        for (a,b),(count,_,*actual) in events[m].items():
            predicted=bridge.reference.event_masses(packed[a],packed[b],g,audit)[1:]
            for j in range(len(LOCATIONS)):
                base_total[j]+=count*predicted[j]
                obs[j]+=actual[j]
        part["maps"][m]=dict(observed=obs,iid=base_total,shifts=model_totals,activity=caps)
    return part


def reduce_groups(ledger,m):
    summaries={}
    for g,pages in ledger.items():
        ps=[p for frames in pages.values() for p in frames if p["pairs"]]
        n=sum(x["pairs"] for x in ps)
        if not n:
            continue
        per=[p["maps"][m] for p in ps]
        observed=[sum(row["observed"][j] for row in per) for j in range(len(LOCATIONS))]
        iid=[sum(row["iid"][j] for row in per) for j in range(len(LOCATIONS))]
        ceilings={}
        for name,jj in (("EDGE",(0,1)),("FIRST",(0,)),("LAST",(1,))):
            bounds=[sum(max([0,*[sum(p["shifts"][k][i][side] for i in jj) for k in MODES]])
                        for p in per) for side in (0,1)]
            assert bounds[0]<=bounds[1]
            ceilings[name]=bounds
        summaries[g]=dict(pairs=n,observed=observed,iid=iid,ceilings=ceilings,
                         parts=len(ps),words=sum(p["words"] for p in ps))
    return summaries


def summarize(ledger,m,seed,audit):
    groups=reduce_groups(ledger,m)
    n=sum(r["pairs"] for r in groups.values())
    k=len(groups)
    obs=[sum(r["observed"][i] for r in groups.values()) for i in range(len(LOCATIONS))]
    checks={}
    for j,(name,ix) in enumerate((("EDGE",(0,1)),("FIRST",(0,)),("LAST",(1,)))):
        values={}
        records=[(g,r["pairs"],sum(r["observed"][i] for i in ix),sum(r["iid"][i] for i in ix),r["ceilings"][name])
                 for g,r in groups.items()]
        needed=dict(pairs=n,groups=k,events=sum(x[2] for x in records),event_groups=sum(x[2]>0 for x in records))
        needed["passes"]=n>=5000 and k>=25 and needed["events"]>=50 and needed["event_groups"]>=15
        report=checks[name]=dict(support=needed,status="UNASSESSABLE")
        if not k:
            continue
        for g,p,c,iid,limits in records:
            values[g]=[F(1000*(c*AREA-iid-bound),AREA*p) for bound in reversed(limits)]
        report.update(observed=float(sum(F(1000*c,p) for _,p,c,_,_ in records)/k),
                      iid=float(sum(F(1000*i,AREA*p) for _,p,_,i,_ in records)/k),
                      ceiling=[float(sum(F(1000*(i+q[j]),AREA*p) for _,p,_,i,q in records)/k) for j in (0,1)])
        if needed["passes"]:
            effect=roles.statistic(values,seed+j,audit,1)
            report.update(status=sites.previous.decision(effect),effect=effect)
    return dict(groups=groups,tests=checks,pairs=n,observed=obs)


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    output={}
    for vi,v in enumerate(VIEWS):
        canon,inverse={},{}
        pages={}
        for locus,row in sorted(entries[v].items()):
            bridge.remember(zip(row["tokens"],row["units"],strict=True),canon,inverse)
            pages.setdefault(row["group"],{}).setdefault(row["page"],[]).extend(ref.half.span(locus,row["tokens"]))
        typed={w:tuple(w) for w in canon}
        alpha={s:chr(0xe000+i) for i,s in enumerate(sorted({u for w in canon.values() for u in w}))}
        ledger,fitted={},{}
        for f in sorted({folds[g] for g in pages}):
            model=ref.hidden.WidthFit([r for g,book in pages.items() if folds[g]!=f for words in book.values() for r in words])
            words=sorted(model.familiar)
            graph,meta=bridge.graph_pair(words,canon,alpha,audit)
            site_graph={}
            rivals={}
            for m,unit in zip(MAPS,(typed,canon),strict=True):
                raw_graph=spans.new_graph(graph[m],words,unit,audit,budget)
                site_graph[m]=sites.partition(raw_graph,unit,audit)
                rivals[m]={k:compile_mode(words,unit,site_graph[m],k) for k in MODES}
            fitted[str(f)]=meta|dict(edges={m:list(map(len,g.edges)) for m,g in site_graph.items()})
            checkpoint(dict(stage="EDGE_MODEL_KEYS",view=v,fold=f,types=len(words)))
            for g,book in sorted(pages.items()):
                if folds[g]!=f:
                    continue
                out=ledger[g]={}
                for p,row in book.items():
                    halves=ref.parity.divide(row,audit)
                    mask=[r for side in halves for r in side if r.word not in model.familiar]
                    fam=[sites.previous.admit(side,model,False) for side in halves]
                    assert sum(map(len,halves))==len(mask)+sum(map(len,fam))
                    out[p]=[evaluate_part(side,fam[1-i],model,site_graph,rivals,audit,budget)
                            for i,side in enumerate(fam)]
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,fold=f,pages=len(book)))
        panels={m:summarize(ledger,m,2042000+100*vi+10*j,audit) for j,m in enumerate(MAPS)}
        if not owned:
            for i,m in enumerate(MAPS):
                a=panels[m]
                assert (a["pairs"],sum(a["observed"]))==sites.ANCHOR[vi][i][:2]
        output[v]=dict(ledger=ledger,panels=panels,fits=fitted)
    states=[p["tests"]["EDGE"]["status"] for v in output.values() for p in v["panels"].values()]
    outcome=("EDGE_MIX_EXCLUDED" if all(x=="POSITIVE" for x in states)
             else "UNASSESSABLE" if "UNASSESSABLE" in states else "OPEN")
    return dict(outcome=outcome,views=output,source_policy_counts=policy,protected_access=False)


def direct_law(q,plan,key_count,d,M,pool,cap):
    ans={}
    for r,distribution in q.items():
        average={}
        for w,p in plan.items():
            average[w]=sum(F(M[k]*h,pool*d[r][k]) for k,h in p.items())
        ans[r]=[
            {w:F(distribution[w],Q)+cap*F(distribution[w],Q)*(F(Q*plan[w].get(k,0),d[r][k])-Q*average[w])
             for w in plan}
            for k in range(key_count)]
    return ans


def qualify():
    words=("ay","cby","pa","pcb","rax","rbcx")
    units={w:tuple(w) for w in words}
    g=bridge.graph_from(([("ay","cby")],[("pa","pcb")],[("rax","rbcx")]))
    fair={w:Q//6+int(i<Q%6) for i,w in enumerate(words)}
    different={w:Q//24*(i+1)+(Q-21*(Q//24) if i==5 else 0) for i,w in enumerate(words)}
    assert sum(fair.values())==sum(different.values())==Q
    for k in MODES:
        p,keys,edge=compile_mode(words,units,g,k)
        for q in ({0:fair,1:fair},{0:fair,1:different}):
            check=profile(q,p,keys,False)
            assert profile(q,p,keys,True)==check
            d,M,pool,h,amp,cap=check
            forced=direct_law(q,p,len(keys),d,M,pool,cap)
            wrong=direct_law(q,p,len(keys),d,M,pool,cap+F(1,Q))
            assert all(sum(g.values())==1 and min(g.values())>=0 for f in forced.values() for g in f)
            assert any(min(g.values())<0 for p_ in wrong.values() for g in p_)
            for r,laws in forced.items():
                assert all(sum(F(n,pool)*l[w] for n,l in zip(M,laws,strict=True))==F(q[r][w],Q) for w in words)
            for idx,route in enumerate(edge):
                old=F(sum(q[0][a]*q[1][b] for a,b,_,_ in route),AREA)
                new=sum(F(n,pool)*sum(f[a]*g_[b] for a,b,_,_ in route)
                        for n,f,g_ in zip(M,forced[0],forced[1],strict=True))
                both=(new-old)*AREA
                spans_=[contracts(q[0],q[1],d[0],d[1],h[0],h[1],M,pool,amp,route,audit)
                        for audit in (False,True)]
                assert spans_[0]==spans_[1] and spans_[0][0]<=both<=spans_[0][1]
                if q[0]==q[1]:
                    assert (both>0)==(LOCATIONS[idx]==k)
    for atoms,cap0 in ((("a",),F()),(("a","b"),F(1))):
        q={0:{w:Q//len(atoms) for w in atoms}}
        p,keys=options(atoms,{w:tuple(w) for w in atoms},"FIRST")
        assert profile(q,p,keys,False)[-1]==cap0
    by_mode={"FIRST":[[500,500],[-101,-100],[0,0]],
             "LAST":[[-70,-70],[400,400],[0,0]]}
    toy=dict(pairs=8000,words=3,maps={"TYPED":dict(observed=[8,9,1],iid=[0,0,0],shifts=by_mode)})
    row=reduce_groups({"f":{"p":[toy]}},"TYPED")["f"]
    assert row["ceilings"]==dict(EDGE=[399,400],FIRST=[500,500],LAST=[400,400])
    assert summarize({},"TYPED",2042000,False)["tests"]["EDGE"]["status"]=="UNASSESSABLE"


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
        assert all(x["tests"]["EDGE"]["support"]["passes"] for v in result["views"].values()
                   for x in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["direct maximal legal activity and marginal-preserving profiles","independent moment rounding and same-mode combined ceiling",
                                "real producer receipt and decision branches","both full invented record and scoring paths"]))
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
