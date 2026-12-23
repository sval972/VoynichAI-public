"""Compare same-word q/y odds laws on supplied canonical cores."""
from collections import Counter, defaultdict
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1376 as prior

base,archive = prior.base,prior.archive
VIEWS = prior.VIEWS
OUT = "results/E1378"
REG = "data/metadata/E1378_registration.json"
METRICS = ("positive_base","negative_base","positive_negative")


def canonical(w):
    q,y = w.startswith("q"),w.endswith("y")
    core = w[int(q):len(w)-int(y)]
    if len(core)<2:
        return core,q,y,"SHORT_CORE"
    if core.startswith("q") or core.endswith("y"):
        return core,q,y,"NONCANONICAL_EDGE"
    return core,q,y,None


def context(previous,j,n):
    role = "SECOND" if j==0 else "LAST" if j==n-1 else "INTERIOR"
    return role+("_Y" if previous.endswith("y") else "_OTHER")


def fit(records,audit):
    if not audit:
        return prior.StoppedUnits(((r["word"],r["context"]) for r in records),prior.GLYPHS)
    z,o,t = defaultdict(Counter),defaultdict(Counter),defaultdict(Counter)
    for r in records:
        role = r["context"]
        stream = (prior.START,prior.START,*r["word"],prior.EOS)
        for x,y,g in zip(stream,stream[1:],stream[2:]):
            z[role][g] += 1
            o[role,y][g] += 1
            t[role,x,y][g] += 1
    lm = dict(alphabet=prior.GLYPHS,forbidden_first=None,total=sum(c.total() for c in z.values()),
              c0=[dict(role=r,counts=c) for r,c in z.items()],
              c1=[dict(role=r,previous=y,counts=c) for (r,y),c in o.items()],
              c2=[dict(role=r,context=[x,y],counts=c) for (r,x,y),c in t.items()])
    return prior.OraclePrior(dict(lm=lm,words=[]),"q")


def forms(core):
    return (core,core+"y","q"+core,"q"+core+"y")


def margins(core,role,model,audit):
    scorer = model.lm_probability if audit else model.probability
    a,b,c,d = (scorer(w,role) for w in forms(core))
    assert min(a,b,c,d)>0 and a*d==b*c
    total = a+b+c+d
    return (c+d)/total,(b+d)/total


def dec(x):
    return D(x.numerator)/D(x.denominator)


def cells(u,v,odds,audit):
    low,high = max(D(0),u+v-1),min(u,v)
    if odds==1:
        x = u*v
    elif audit:
        k = odds-1
        b = 1+k*(u+v)
        x = 2*odds*u*v/(b+(b*b-4*k*odds*u*v).sqrt())
    else:
        for _ in range(170):
            x = (low+high)/2
            if x*(1-u-v+x)<odds*(u-x)*(v-x):
                low = x
            else:
                high = x
        x = (low+high)/2
    result = (1-u-v+x,v-x,u-x,x)
    assert min(result)>0 and abs(sum(result)-1)<D("1e-44")
    assert abs(result[2]+result[3]-u)<D("1e-44") and abs(result[1]+result[3]-v)<D("1e-44")
    assert abs(result[0]*result[3]-odds*result[1]*result[2])<D("1e-44")
    return result


def probabilities(core,role,model,audit):
    u,v = margins(core,role,model,audit)
    with localcontext() as ctx:
        ctx.prec = 55
        return tuple(cells(dec(u),dec(v),r,audit) for r in (D(1),D(2),D("0.5")))


def prepare(frame,split,folds,v):
    ids = [prior.prior.old.u.admit(r,split) for r in frame]
    assert len(ids)==len({r["source_index"] for r in ids})==len({r["locus"] for r in ids})
    assert (len(ids),len({r["group"] for r in ids}))==((682,43) if v=="ZL_EVA" else (1575,45))
    records = []
    for r in frame:
        assert r["fold"]==folds[r["group"]]
        words = prior.prior.old.u.words(r["line"])
        for j,w in enumerate(words[1:]):
            assert set(w)<=set(prior.GLYPHS)
            core,q,y,why = canonical(w)
            records.append(dict(source_index=r["source_index"],group=r["group"],fold=r["fold"],slot=j+1,
                                word=w,core=core,q=q,y=y,why=why,context=context(words[j],j,len(words)-1)))
    fit_sets,targets = {},{}
    novel = []
    for f in range(5):
        train = [r for r in records if r["fold"]!=f]
        query = [r for r in records if r["fold"]==f]
        assert {r["group"] for r in train}.isdisjoint(r["group"] for r in query)
        cores = {r["core"] for r in train if r["why"] is None}
        for r in query:
            r["novel"] = r["why"] is None and r["core"] not in cores
            if r["novel"]:
                novel.append(r)
        fit_sets[f],targets[f] = train,query
    support = dict(words=len(records),admitted=sum(r["why"] is None for r in records),
                   exclusions=dict(Counter(r["why"] for r in records if r["why"])),
                   novel=len(novel),groups=len({r["group"] for r in novel}),
                   q=sum(r["q"] for r in novel),y=sum(r["y"] for r in novel),
                   both=sum(r["q"] and r["y"] for r in novel),
                   both_groups=len({r["group"] for r in novel if r["q"] and r["y"]}))
    support["passes"] = (support["novel"]>=800 and support["groups"]>=25 and min(support["q"],support["y"])>=25
                         and support["both"]>=10 and support["both_groups"]>=6)
    return ids,fit_sets,targets,support


def project(r):
    return {k:r[k] for k in ("source_index","group","fold","slot","q","y","why","context","novel")}


def score(fit_sets,targets,audit,seed,budget):
    by_stratum = {s:defaultdict(list) for s in ("all","novel")}
    rows = []
    for f,train in fit_sets.items():
        model = fit(train,audit)
        cache = {}
        for r in targets[f]:
            entry = project(r)
            if r["why"] is None:
                key = r["core"],r["context"]
                if key not in cache:
                    cache[key] = probabilities(*key,model,audit)
                cell = 2*r["q"]+r["y"]
                a,b,c = (law[cell] for law in cache[key])
                gains = (prior.log2(float(b/a)),prior.log2(float(c/a)),prior.log2(float(b/c)))
                entry["probabilities"] = [float(x) for x in (a,b,c)]
                entry["scores"] = dict(zip(METRICS,gains))
                by_stratum["all"][r["group"]].append(gains)
                if r["novel"]:
                    by_stratum["novel"][r["group"]].append(gains)
            rows.append(entry)
        budget()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for name,groups in by_stratum.items():
        summaries[name] = {}
        for j,k in enumerate(METRICS):
            rs = [dict(group=g,glyphs=len(xs),gain_bits=fsum(x[j] for x in xs)) for g,xs in sorted(groups.items())]
            summaries[name][k] = sampler(rs,seed)["summary"]
            summaries[name][k]["negative_groups"] = sum(r["gain_bits"]<-1e-9*r["glyphs"] for r in rs)
    return rows,summaries


def decision(summaries):
    vals = [s["novel"] for s in summaries.values()]
    if all(r[k]["mean"]>.01 and r[k]["low"]>0 for r in vals for k in ("positive_base","positive_negative")):
        return "POSITIVE_WINS"
    if all(r["negative_base"]["mean"]>.01 and r["negative_base"]["low"]>0 and
           r["positive_negative"]["mean"]<-.01 and r["positive_negative"]["high"]<0 for r in vals):
        return "NEGATIVE_WINS"
    if all(r[k]["mean"]<-.01 and r[k]["high"]<0 for r in vals for k in ("positive_base","negative_base")):
        return "INDEPENDENT_WINS"
    return "UNRESOLVED"


def run(read,audit,budget):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    data = {v:prepare(read(f"results/E1165/v1/{v}/frame.json.gz"),split,folds,v) for v in VIEWS}
    views = {v:dict(identities=ids,support=s) for v,(ids,_,_,s) in data.items()}
    if not all(r["support"]["passes"] for r in views.values()):
        for v,(_,_,targets,_) in data.items():
            views[v]["rows"] = [project(r) for cases in targets.values() for r in cases]
        return dict(outcome="UNASSESSABLE_SUPPORT",views=views,summaries={})
    summaries = {}
    for i,(v,(_,fits,targets,_)) in enumerate(data.items()):
        views[v]["rows"],summaries[v] = score(fits,targets,audit,1378000+i,budget)
    return dict(outcome=decision(summaries),views=views,summaries=summaries)


def selfcheck(audit):
    assert canonical("qaty")==("at",True,True,None)
    assert canonical("qatyy")[-1]=="NONCANONICAL_EDGE" and canonical("qy")[-1]=="SHORT_CORE"
    with localcontext() as ctx:
        ctx.prec = 55
        u,v = D("0.4"),D("0.6")
        for r in (D("0.5"),D(1),D(2)):
            a = cells(u,v,r,audit)
            b = cells(u,v,r,not audit)
            assert max(abs(x-y) for x,y in zip(a,b))<D("1e-44")
            assert abs(a[0]*a[3]/(a[1]*a[2])-r)<D("1e-44")
    model = fit([dict(word=w,context="SECOND_Y") for w in ("at","qaty","aty","bat")],audit)
    a = probabilities("at","SECOND_Y",model,audit)
    assert a[1][3]>a[0][3]>a[2][3]


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed==prior.prior.prior.sources() and len(allowed)==2
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    if preflight:
        print(f"{phase}: core reconstruction, exact factorization and odds fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start = time.monotonic()
    consumed = []
    def budget():
        assert time.monotonic()-start<90
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(p):
                budget()
                assert p in allowed and p not in consumed
                journal.write(json.dumps(dict(path=p,digest=allowed[p]))+"\n")
                journal.flush()
                consumed.append(p)
                return json.loads(archive.read_once(p,allowed[p],cap=4*1024**2))
            result = run(read,audit,budget)
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"same-word edge coupling")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<8*1024**2
        base.write(output,result,True)
        budget()
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       summaries=result["summaries"],support={v:r["support"] for v,r in result["views"].items()},
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
