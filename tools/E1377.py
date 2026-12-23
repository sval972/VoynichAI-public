"""Test weighting replacement glyphs by the off-fold stopped-word law."""
from collections import Counter, defaultdict
from fractions import Fraction as F
import json
from math import fsum, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1376 as prior

base,archive = prior.base,prior.archive
VIEWS = prior.VIEWS
OUT = "results/E1377"
REG = "data/metadata/E1377_registration.json"
CLOSURE = "data/metadata/E1376_exposure_and_closure.json"
METRICS = ("persistence","interaction","redraw_weighting","shared_weighting")


def sources():
    c = base.load(CLOSURE)
    assert c["closed"] and c["auditor"]["status"]=="AUDIT_PASS"
    return {p:prior.prior.prior.sources() | c[p]["outputs"] for p in ("producer","auditor")}


def language_model(counts,alphabet,audit):
    if not audit:
        return prior.StoppedUnits(((w,prior.ROLE) for w,n in counts.items() for _ in range(n)),alphabet)
    z,o,t = Counter(),defaultdict(Counter),defaultdict(Counter)
    for w,n in counts.items():
        stream = (prior.START,prior.START,*w,prior.EOS)
        for x,y,g in zip(stream,stream[1:],stream[2:]):
            z[g] += n
            o[y][g] += n
            t[x,y][g] += n
    lm = dict(alphabet=alphabet,forbidden_first=None,total=z.total(),
              c0=[dict(role=prior.ROLE,counts=z)],
              c1=[dict(role=prior.ROLE,previous=y,counts=c) for y,c in o.items()],
              c2=[dict(role=prior.ROLE,context=k,counts=c) for k,c in t.items()])
    return prior.OraclePrior(dict(lm=lm,words=[]),"q")


def factor(model,w,j):
    if j==0:
        options,ps = model.initial(prior.ROLE)
        return ps[options.index(w[0])]
    context = (prior.START,w[0]) if j==1 else (w[j-2],w[j-1])
    symbol = w[j] if j<len(w) else prior.EOS
    return model.row(prior.ROLE,context)[model.options.index(symbol)]


def spell(model,w,audit):
    return model.lm_probability(w,prior.ROLE) if audit else model.probability(w,prior.ROLE)


def local_weights(model,a,j,alphabet,audit):
    words = [a[:j]+x+a[j+1:] for x in alphabet if x!=a[j]]
    if audit:
        scores = [spell(model,w,True) for w in words]
    else:
        scores = [prod(factor(model,w,k) for k in range(j,min(j+3,len(w)+1))) for w in words]
    mass = sum(scores,F())
    assert mass>0 and min(scores)>0
    return {w:p/mass for w,p in zip(words,scores,strict=True)}


def setup(counts,targets,alphabet,audit,budget):
    model = language_model(counts,alphabet,audit)
    uniform = prior.candidates(counts,targets,alphabet,audit)
    weighted = {w:{} for w in targets}
    requests = defaultdict(list)
    for w,inc in uniform.items():
        for a in inc:
            if a==w:
                weighted[w][a] = F(1,2)
            else:
                j = next(i for i,(x,y) in enumerate(zip(a,w,strict=True)) if x!=y)
                requests[a,j].append(w)
    for i,((a,j),ws) in enumerate(sorted(requests.items())):
        choices = local_weights(model,a,j,alphabet,audit)
        assert sum(choices.values())==1
        for w in ws:
            weighted[w][a] = choices[w]/(2*len(a))
        if i%100==0:
            budget()
    total = counts.total()
    pi = {a:F(n,total) for a,n in counts.items()}
    ratios,boosts,marginal_changes = {},{},{}
    # Summing distinct target masses exactly would create needless giant denominators.
    mu_checks = []
    for w in sorted(targets):
        assert uniform[w].keys()==weighted[w].keys()
        bg = 3*spell(model,w,audit)/4
        mu = sum((pi[a]*p for a,p in weighted[w].items()),F())
        mu_old = sum((pi[a]*p for a,p in uniform[w].items()),F())
        q = bg+mu/4
        ratios[w] = prior.log_fraction(bg/q)
        boosts[w] = {a:prior.log_fraction(p/(4*bg)) for a,p in weighted[w].items()}
        marginal_changes[w] = prior.log_fraction(q/(bg+mu_old/4))/prior.LN2
        mu_checks.append(float(mu))
    assert 0<=fsum(mu_checks)<=1+1e-10
    return pi,ratios,boosts,marginal_changes,len(requests)


def summarize(groups,audit,seed):
    sampler = base.reference_bootstrap if audit else base.bootstrap
    out = {}
    for k in METRICS:
        rows = [dict(group=g,glyphs=r["n"],gain_bits=fsum(r[k])) for g,r in sorted(groups.items()) if r["n"]]
        out[k] = sampler(rows,seed)["summary"]
        out[k]["negative_groups"] = sum(r["gain_bits"] < -1e-9*r["glyphs"] for r in rows)
    return out


def score(fits,reference,audit,seed,budget):
    strata = {s:defaultdict(lambda:dict(n=0,**{k:[] for k in METRICS})) for s in ("all","novel")}
    by_id = {r["source_index"]:r for r in reference["rows"]}
    assert len(by_id)==len(reference["rows"])
    result,sites = [],{}
    for f,(counts,targets) in fits.items():
        words = {w for _,tail in targets for w in tail}
        pi,ratio,boosts,change,n = setup(counts,words,prior.GLYPHS,audit,budget)
        sites[str(f)] = n
        for row,tail in targets:
            j,g = row["source_index"],row["group"]
            old = by_id[j]
            novel = [w not in counts for w in tail]
            assert (old["group"],old["fold"],old["novel"])==(g,f,novel)
            values = prior.incremental(tail,pi,ratio,boosts,audit)
            assert abs(values[0])<1e-9
            values[0] = 0.
            tokens = {k:[] for k in METRICS}
            for w,is_novel,x,y in zip(tail,novel,values,old["scores"]["edit_redraw"],strict=True):
                gains = dict(persistence=x,interaction=x-y,redraw_weighting=change[w],
                             shared_weighting=change[w]+x-y)
                for k,z in gains.items():
                    tokens[k].append(z)
                for name in ("all","novel") if is_novel else ("all",):
                    group = strata[name][g]
                    group["n"] += 1
                    for k,z in gains.items():
                        group[k].append(z)
            result.append(dict(source_index=j,group=g,fold=f,novel=novel,scores=tokens))
        budget()
        print(f,"fold weighted alternatives and literal predictions checked",flush=True)
    assert len(result)==len(by_id)
    return dict(rows=result,anchor_sites=sites),{s:summarize(groups,audit,seed) for s,groups in strata.items()}


def run(read,phase,audit,budget):
    old = read(f"{prior.OUT}/{phase}.json.gz")
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views,summaries = {},{}
    for i,v in enumerate(VIEWS):
        ids,fits,support = prior.prepare(read(f"results/E1165/v1/{v}/frame.json.gz"),split,folds,v)
        ref = old["views"][v]
        assert ids==ref["identities"] and support==ref["support"] and support["passes"]
        result,summaries[v] = score(fits,ref,audit,1377000+i,budget)
        views[v] = dict(identities=ids,support=support,**result)
    vals = [s["novel"][k] for s in summaries.values() for k in ("persistence","interaction")]
    outcome = "WEIGHTED_PERSISTENCE" if all(r["mean"]>.01 and r["low"]>0 for r in vals) else "UNRESOLVED"
    return dict(outcome=outcome,views=views,summaries=summaries)


def selfcheck(audit):
    counts = Counter({"a":2,"at":3,"ab":1,"baa":3})
    alphabet = ("a","b","t")
    model = language_model(counts,alphabet,audit)
    for w in counts:
        for j in range(len(w)):
            choices = local_weights(model,w,j,alphabet,audit)
            full = prior.background(counts,set(choices),alphabet,True)
            assert choices=={x:p/sum(full.values()) for x,p in full.items()}
    words = {"a","b","t","at","ab","bt","bb","baa","ta","aat"}
    pi,ratio,boosts,delta,_ = setup(counts,words,alphabet,audit,lambda:None)
    for w in words:
        assert abs(prior.incremental([w],pi,ratio,boosts,audit)[0])<1e-12
    line = ["at","bt","aat","ab"]
    a = prior.incremental(line,pi,ratio,boosts,False)
    b = prior.incremental(line,pi,ratio,boosts,True)
    assert all(abs(x-y)<1e-12 for x,y in zip(a,b)) and any(delta.values())


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    assert reg["sources"]==sources()
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    allowed = reg["sources"][phase]
    assert len(allowed)==3
    if preflight:
        print(f"{phase}: affected factors, finite normalization and literal score fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start = time.monotonic()
    consumed = []
    def budget():
        assert time.monotonic()-start<180
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(p):
                budget()
                assert p in allowed and p not in consumed
                journal.write(json.dumps(dict(path=p,digest=allowed[p]))+"\n")
                journal.flush()
                consumed.append(p)
                return json.loads(archive.read_once(p,allowed[p],cap=4*1024**2))
            result = run(read,phase,audit,budget)
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"shape-weighted substitution")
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
