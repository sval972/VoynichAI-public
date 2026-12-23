"""Locate one-edit opportunity deficits at group-pool or line scope."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1367 as prior

base, archive, old = prior.base, prior.archive, prior.old
VIEWS = prior.prior.VIEWS
OUT = "results/E1368"
REG = "data/metadata/E1368_registration.json"
CLOSURE = "data/metadata/E1367_exposure_and_closure.json"
METRICS = ("pool","concentration")


def sources():
    c = base.load(CLOSURE)
    assert c["closed"] and c["auditor"]["status"]=="AUDIT_PASS"
    original = base.load(old.LIST)["sources"]
    return {phase:original | c[phase]["outputs"] for phase in ("producer","auditor")}


def substitutes(words,audit):
    if audit:
        alphabet = set("".join(words))
        return sum(n*words.get(w[:i]+b+w[i+1:],0) for w,n in words.items()
                   for i,a in enumerate(w) for b in alphabet if b>a)
    seen = Counter()
    matches = 0
    for w,n in words.items():
        for i in range(len(w)):
            key = i,w[:i],w[i+1:]
            matches += n*seen[key]
            seen[key] += n
    return matches


def indels(short,long,audit):
    hits = 0
    for w,n in long.items():
        if audit:
            # Deleting any position in a run of equal letters gives the same word.
            relatives = (w[:i]+w[i+1:] for i in range(len(w)) if not i or w[i]!=w[i-1])
        else:
            relatives = {w[:i]+w[i+1:] for i in range(len(w))}
        hits += n*sum(short.get(x,0) for x in relatives)
    return hits


def cells(pool,edges,audit):
    ans = {}
    for a in sorted(pool):
        for b in (a,a+1):
            if b not in pool:
                continue
            left,right = pool[a],pool[b]
            n,m = left.total(),right.total()
            denom = n*(n-1)//2 if a==b else n*m
            if not denom:
                assert not edges[a,b]
                continue
            hits = substitutes(left,audit) if a==b else indels(left,right,audit)
            assert 0<=hits<=denom
            ans[f"{a}/{b}"] = dict(edges=edges[a,b],pairs=denom,hits=hits)
    assert sum(r["edges"] for r in ans.values())==sum(n for (a,b),n in edges.items() if b-a<=1)
    return ans


def cohort(lines,original,audit,budget):
    accum = defaultdict(lambda:dict(pool=defaultdict(Counter),edges=Counter(),lines=0))
    for g,words in lines:
        row = accum[g]
        row["lines"] += 1
        tail = words[1:]
        for w in tail:
            row["pool"][len(w)][w] += 1
        row["edges"].update(tuple(sorted((len(a),len(b)))) for a,b in zip(tail,tail[1:]))
    recovered = prior.cohort(lines,audit)
    assert recovered==original
    groups = {}
    for g,r in sorted(accum.items()):
        cs = cells(r["pool"],r["edges"],audit)
        obs = recovered["groups"][g]
        assert r["edges"].total()==obs["pairs"] and r["lines"]==obs["lines"]
        pool = sum((x["edges"]*F(x["hits"],x["pairs"]) for x in cs.values()),F())
        groups[g] = dict(pairs=obs["pairs"],cells=cs,pool=str(pool),
                         concentration=str(F(obs["inventory"])-pool))
        budget()
    result = {k:fsum(float(1000*F(row[k])/row["pairs"]) for row in groups.values())/len(groups)
              for k in METRICS}
    assert abs(fsum(result.values())-original["inventory"])<1e-10
    return dict(groups=groups,**result)


def split_gap(original,simulated):
    vocab,shape,missing = F(),F(),F()
    for k in sorted(original["cells"].keys()|simulated["cells"].keys()):
        a,b = original["cells"].get(k),simulated["cells"].get(k)
        wa,pa = (F(a["edges"],original["pairs"]),F(a["hits"],a["pairs"])) if a else (F(),F())
        wb,pb = (F(b["edges"],simulated["pairs"]),F(b["hits"],b["pairs"])) if b else (F(),F())
        if a and b:
            vocab += (wa+wb)*(pa-pb)/2
            shape += (pa+pb)*(wa-wb)/2
        else:
            missing += wa*pa-wb*pb
    assert vocab+shape+missing==F(original["pool"])/original["pairs"]-F(simulated["pool"])/simulated["pairs"]
    return vocab,shape,missing


def compare(v,actual,cohorts):
    support, summary = {},{}
    for k in METRICS:
        groups = [g for g,r in actual["groups"].items() if len({c["groups"][g][k] for c in cohorts})>1]
        pairs = sum(actual["groups"][g]["pairs"] for g in groups)
        support[k] = dict(mutable_groups=len(groups),pairs=pairs,passes=len(groups)>=10 and pairs>=1000)
        summary[k] = prior.prior.envelope(actual[k],[c[k] for c in cohorts])
    diagnostics = []
    for c in cohorts:
        rows = [split_gap(a,c["groups"][g]) for g,a in actual["groups"].items()]
        row = {k:float(1000*sum(xs,F())/len(rows))
               for k,xs in zip(("vocabulary","length_slots","nonoverlap"),zip(*rows,strict=True),strict=True)}
        assert abs(fsum(row.values())-(actual["pool"]-c["pool"]))<1e-10
        diagnostics.append(row)
    return dict(view=v,support=support,summary=summary,diagnostics=diagnostics)


def decision(views,k):
    if not all(r["support"][k]["passes"] for r in views.values()):
        return "UNASSESSABLE"
    rs = [r["summary"][k] for r in views.values()]
    if all(r["observed"]>r["high"] and r["observed"]-r["median"]>1 for r in rs):
        return "UNDER"
    if all(r["observed"]<r["low"] and r["median"]-r["observed"]>1 for r in rs):
        return "OVER"
    if all(r["low"]<=r["observed"]<=r["high"] and abs(r["observed"]-r["median"])<=1 for r in rs):
        return "WITHIN"
    return "UNRESOLVED"


def run(audit,read,budget,phase):
    split = base.load("data/metadata/folio_split.json")
    reference = read(f"{prior.OUT}/{phase}.json.gz")
    views = {}
    total = 0
    for i,v in enumerate(VIEWS):
        frame = read(f"results/E1165/v1/{v}/frame.json.gz")
        ids = {r["source_index"]:(old.u.admit(r,split),r["line"]) for r in frame}
        assert len(ids)==len(frame) and [r for r,_ in ids.values()]==reference["identity"][v]
        actual = cohort([(r["group"],old.u.words(line)) for r,line in ids.values()],
                        reference["observed"][v],audit,budget)
        samples = [[] for _ in range(39)]
        for f in range(5):
            expected = {j for j,(r,_) in ids.items() if r["fold"]==f}
            for k in range(39):
                p = f"results/E1137/v1/{v}/fold{f}/cohort_{k}.json.gz"
                packet = read(p)
                assert tuple(packet[x] for x in ("configuration","fold","rep","seed","conditional_local_composition"))==(
                    v,f,k,1137000+1000000*i+1000*f+k,True)
                seen = set()
                for row in packet["records"]:
                    j = row["source_index"]
                    assert j in expected and j not in seen
                    seen.add(j)
                    ident,line = ids[j]
                    assert all(row[x]==y for x,y in ident.items())
                    assert old.u.validate(line,row["line"],audit)
                    assert line[:2]==row["line"][:2] and line[-2:]==row["line"][-2:]
                    samples[k].append((row["group"],old.u.words(row["line"])))
                assert seen==expected
                total += len(seen)
            print(v,f,"verified",total,flush=True)
        cohorts = [cohort(rows,ref,audit,budget) for rows,ref in zip(samples,reference["cohorts"][v],strict=True)]
        views[v] = compare(v,actual,cohorts) | dict(original=actual,cohorts=cohorts)
    assert total==88023==reference["surrogate_lines"]
    return dict(views=views,outcome={k:decision(views,k) for k in METRICS},surrogate_lines=total)


def selfcheck(audit):
    short = Counter(["at","ab","ab","bb","aa","ba","ba"])
    long = Counter(["aaa","aat","abb","bab","aaa","aba"])
    ss,ll = list(short.elements()),list(long.elements())
    assert substitutes(short,audit)==sum(prior.edit(a,b,audit) for a,b in combinations(ss,2))
    assert indels(short,long,audit)==sum(prior.edit(a,b,audit) for a,b in product(ss,ll))
    a = dict(pairs=4,pool="2",cells={"1/2":{"edges":4,"pairs":2,"hits":1}})
    b = dict(pairs=4,pool="1",cells={"1/2":{"edges":4,"pairs":4,"hits":1}})
    assert split_gap(a,b)==(F(1,4),0,0)
    assert split_gap(a,dict(pairs=4,pool="0",cells={}))==(0,0,F(1,2))


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    assert reg["sources"]==sources()
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    allowed = reg["sources"][phase]
    assert len(allowed)==393
    if preflight:
        print(f"{phase}: weighted edit and exact gap fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(source_count=len(allowed)))
    start = time.monotonic()
    consumed = []
    def budget():
        assert time.monotonic()-start<300
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(p):
                budget()
                assert p in allowed and p not in consumed
                journal.write(json.dumps(dict(path=p,digest=allowed[p]))+"\n")
                journal.flush()
                consumed.append(p)
                return json.loads(archive.read_once(p,allowed[p]))
            result = run(audit,read,budget,phase)
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"group-pool near-edit comparison")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<16*1024**2
        base.write(output,result,True)
        budget()
        summaries = {v:{k:{a:b for a,b in s.items() if a!="values"}
                        for k,s in r["summary"].items()} for v,r in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       summaries=summaries,support={v:r["support"] for v,r in result["views"].items()},
                       outputs={output:base.sha(output)},sources_consumed=len(consumed),
                       surrogate_lines=result["surrogate_lines"],seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
