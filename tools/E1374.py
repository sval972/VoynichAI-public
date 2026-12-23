"""Score a single direct or bridged dependent pair in otherwise independent tails."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
import json
from math import comb, fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1373 as prior

gen, family = prior.gen,prior.prior
base, archive = prior.base,prior.archive
VIEWS = prior.VIEWS
OUT = "results/E1374"
REG = "data/metadata/E1374_registration.json"
CLOSURE = "data/metadata/E1373_exposure_and_closure.json"
GEN_CLOSURE = "data/metadata/E1372_exposure_and_closure.json"
METRICS = ("direct_redraw","direct_edit","direct_bridge","bridge_redraw","bridge_edit")


def sources():
    c = base.load(CLOSURE)
    assert c["closed"] and c["auditor"]["status"]=="AUDIT_PASS"
    return {p:gen.sources() | c[p]["outputs"] for p in ("producer","auditor")}


def pair_probability(m):
    if m<2:
        return F()
    # The binomial common factor cancels, leaving odds 1/3 per success.
    n = comb(m,2)
    return F(n,9+3*m+n)


def pair_scores(counts,kernel,a,b,audit):
    total = counts.total()
    direct = kernel[a].get(b,0)*F(total,counts[b])
    if audit:
        bridge = sum((F(counts[h]*total,counts[a]*counts[b])*kernel[h][a]*kernel[h][b]
                      for h in kernel[a].keys() & kernel[b].keys()),F())
    else:
        bridge = sum((p*kernel[h].get(b,0) for h,p in kernel[a].items()),F())*F(total,counts[b])
    return direct,bridge


def line_scores(words,counts,kernel,audit,cache):
    m = len(words)
    if m<2:
        return 0.,0.
    q = pair_probability(m)
    accum = [F(),F()]
    if audit:
        events = ((a,b,1) for i,a in enumerate(words) for j,b in enumerate(words) if i!=j)
        denom = m*(m-1)
    else:
        frequencies = Counter(words)
        events = ((a,b,comb(frequencies[a],2) if a==b else frequencies[a]*frequencies[b])
                  for a,b in combinations_with_replacement(sorted(frequencies),2))
        denom = comb(m,2)
    for a,b,n in events:
        if not n:
            continue
        key = (a,b) if a<=b else (b,a)
        if key not in cache:
            cache[key] = pair_scores(counts,kernel,*key,audit)
        for j,x in enumerate(cache[key]):
            accum[j] += n*x
    return tuple(log2(1-q+q*x/denom) for x in accum)


def score_view(frame,v,parent,moments,audit,budget):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    ids,fits,coverage,support = family.prepare(frame,v,split,folds)
    assert support==parent["support"] and support["passes"] and ids==parent["identity"]
    previous = {r["source_index"]:r for r in parent["rows"]}
    group_rows = defaultdict(list)
    expected = defaultdict(lambda:[[0.,0.],[0.,0.]])
    rows = []
    for f,counts in fits.items():
        kernel = family.kernel(counts,audit)
        meta = dict(vocabulary=len(counts),fitting_tokens=counts.total(),
                    undirected_edges=sum(len(r)-1 for r in kernel.values())//2)
        assert meta==parent["fit"][str(f)]
        cache = {}
        start,end = moments["fold_endpoints"][str(f)]
        self_rate = float(sum((p*kernel[w][w] for w,p in counts.items()),F())/counts.total())
        direct_pair = (self_rate,1-self_rate)
        for j,fold,g,n,known in coverage:
            if fold!=f:
                continue
            orig = previous[j]
            assert (orig["group"],orig["fold"],orig["slots"],orig["known"])==(g,f,n,len(known))
            d,b = line_scores(known,counts,kernel,audit,cache)
            e = orig["edit_redraw"]
            record = dict(source_index=j,group=g,slots=n,known=len(known),
                          direct_redraw=d,direct_edit=d-e,direct_bridge=d-b,bridge_redraw=b,bridge_edit=b-e)
            rows.append(record)
            group_rows[g].append(record)
            q = float(pair_probability(len(known)))
            for m,pair in enumerate((direct_pair,end)):
                for k,(baseline,p) in enumerate(zip(start,pair)):
                    expected[g][m][k] += comb(len(known),2)*baseline+q*(p-baseline)
        budget()
    assert len(rows)==len(ids)
    group_data = {}
    for g,rs in sorted(group_rows.items()):
        ref = moments["groups"][g]
        total = sum(comb(r["slots"],2) for r in rs)
        assert total==ref["total_pairs"]
        assert sum(comb(r["known"],2) for r in rs)==ref["known_pairs"]
        group_data[g] = dict(slots=sum(r["slots"] for r in rs),gains={k:fsum(r[k] for r in rs) for k in METRICS},
                             expected=[[1000*x/total for x in items] for items in expected[g]],
                             observed=ref["observed"])
    return dict(rows=rows,groups=group_data,support=support)


def summarize(group_data,audit,seed):
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for k in METRICS:
        rows = []
        for g,r in group_data.items():
            total,n = r["gains"][k],r["slots"]
            rows.append(dict(group=g,glyphs=n,gain_bits=total))
        summaries[k] = sampler(rows,seed)["summary"]
        summaries[k]["negative_groups"] = sum(r["gain_bits"] < -1e-9*r["glyphs"] for r in rows)
    return summaries


def decision(summaries):
    if all(s[k]["mean"]>.01 and s[k]["low"]>0 for s in summaries.values()
           for k in ("direct_redraw","direct_edit","direct_bridge")):
        return "DIRECT_WINS"
    if all(s[k]["mean"]>.01 and s[k]["low"]>0 for s in summaries.values()
           for k in ("bridge_redraw","bridge_edit")) and all(
               s["direct_bridge"]["mean"]<-.01 and s["direct_bridge"]["high"]<0 for s in summaries.values()):
        return "BRIDGE_WINS"
    return "UNRESOLVED"


def run(read,phase,audit,budget):
    parent = read(f"{family.OUT}/producer.json.gz")
    gen.gate(parent,audit)
    assert base.load(GEN_CLOSURE)["auditor"]["status"]=="AUDIT_PASS"
    moments = read(f"{prior.OUT}/{phase}.json.gz")
    views = {v:score_view(read(f"results/E1165/v1/{v}/frame.json.gz"),v,parent["views"][v],
                          moments["views"][v],audit,budget) for v in VIEWS}
    summaries = {v:summarize(r["groups"],audit,1374000+i) for i,(v,r) in enumerate(views.items())}
    diagnostics = {}
    for v,x in views.items():
        rows = list(x["groups"].values())
        diagnostics[v] = dict(observed=[fsum(r["observed"][k] for r in rows)/len(rows) for k in range(2)],
                              expected={m:[fsum(r["expected"][j][k] for r in rows)/len(rows) for k in range(2)]
                                        for j,m in enumerate(("DIRECT","BRIDGE"))})
    return dict(outcome=decision(summaries),summaries=summaries,moments=diagnostics,views=views)


def selfcheck(audit):
    counts = Counter({"at":2,"ab":1,"bb":1})
    kernel = family.kernel(counts,audit)
    assert pair_probability(0)==0 and pair_probability(2)==F(1,16)
    for m in (2,3):
        total = [0.,0.]
        first = defaultdict(lambda:[0.,0.])
        for words in product(counts,repeat=m):
            p = F(1)
            for w in words:
                p *= F(counts[w],counts.total())
            for j,value in enumerate(line_scores(words,counts,kernel,audit,{})):
                probability = float(p)*2**value
                total[j] += probability
                first[words[0]][j] += probability
        assert all(abs(x-1)<1e-12 for x in total)
        assert all(abs(x-counts[w]/counts.total())<1e-12 for w,items in first.items() for x in items)
    assert line_scores(["at"],counts,kernel,audit,{})==(0.,0.)


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    assert reg["sources"]==sources()
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    allowed = reg["sources"][phase]
    assert len(allowed)==4
    if preflight:
        print(f"{phase}: pair count probability, normalization and single-word marginals passed")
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
            result = run(read,phase,audit,budget)
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"single coupled pair")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<4*1024**2
        base.write(output,result,True)
        budget()
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       summaries=result["summaries"],moments=result["moments"],
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
