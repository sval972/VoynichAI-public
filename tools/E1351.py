"""Compare repeat concentration on the exact paired uncertain-gap cohort."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
import json
from math import comb
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1254 as prior
from tools import E1350 as known
from tools.E1347 import match_probability

base = prior.base
POLICIES = prior.POLICIES
SOURCE, DIGEST = next(iter(prior.SOURCES.items()))
REG = "data/metadata/E1351_registration.json"
OUT = "results/E1351"
ROLE_NAMES = ("first","interior","last")
ROLE_PAIRS = tuple(combinations_with_replacement(ROLE_NAMES,2))


def role(i,n):
    if n==1:
        return "single"
    return "first" if i==0 else "last" if i==n-1 else "interior"


def within_count(bins):
    counts = defaultdict(lambda:[0,0])
    for n,c in bins.items():
        for a,b in ROLE_PAIRS:
            x,y = c[a],c[b]
            if a==b:
                trials = comb(x.total(),2)
                seen = sum(comb(k,2) for k in x.values())
            else:
                trials = x.total()*y.total()
                seen = sum(v*y[w] for w,v in x.items())
            if trials:
                counts[n,a,b] = [trials,seen]
    return counts


def direct_count(words):
    counts = defaultdict(lambda:[0,0])
    for (i,x),(j,y) in combinations(enumerate(words),2):
        if len(x)==len(y):
            a,b = role(i,len(words)),role(j,len(words))
            q = counts[len(x),a,b]
            q[0] += 1
            q[1] += x==y
    return counts


def pool_probability(x,y,same,audit):
    if same:
        return match_probability(x,audit)
    if audit:
        numerator = sum(x[w]*y[w] for w in set(x)&set(y))
    else:
        numerator = sum(n*y[w] for w,n in x.items())
    return Fraction(numerator,x.total()*y.total())


def select(rows,audit,budget):
    pools = defaultdict(Counter)
    for r in rows:
        words = r["line"].split(" ")
        for i,w in enumerate(words):
            pools[r["group"],len(w),role(i,len(words))][w] += 1
    cache, cells = {},defaultdict(list)
    all_pairs = 0
    for r in rows:
        budget()
        words = r["line"].split(" ")
        size = (len(words)>=4)+(len(words)>=7)
        all_pairs += comb(len(words),2)
        if audit:
            counts = direct_count(words)
        else:
            bins = defaultdict(lambda:defaultdict(Counter))
            for i,w in enumerate(words):
                bins[len(w)][role(i,len(words))][w] += 1
            counts = within_count(bins)
        for (n,a,b),(trials,seen) in counts.items():
            g = r["group"]
            key = g,n,a,b
            if key not in cache:
                cache[key] = pool_probability(pools[g,n,a],pools[g,n,b],a==b,audit)
            p = cache[key]
            assert 0<=seen<=trials and 0<=p<=1
            cell = n,a,b,size,sum(p>=e for e in known.EDGES)
            cells[cell].append((g,trials,seen,p))
    return cells,all_pairs


def decide(summary,difference):
    if not summary:
        return "UNASSESSABLE_POLICY_OVERLAP"
    both = all(x["mean"]>.005 and x["low"]>0 for x in summary.values())
    shifted = ((difference["mean"]>.005 and difference["low"]>0) or
               (difference["mean"]<-.005 and difference["high"]<0))
    if both:
        if difference["low"]>=-.005 and difference["high"]<=.005:
            return "CONCENTRATION_PERSISTS_WITHIN_POLICY_MARGIN"
        if shifted:
            return "BOTH_POSITIVE_DIFFERENT_MAGNITUDES"
        return "BOTH_POSITIVE_DIFFERENCE_UNRESOLVED"
    if shifted:
        return "POLICY_SENSITIVE_CONCENTRATION"
    return "UNRESOLVED"


def run(packet,scope,split,audit,budget):
    frame = prior.layout.project(packet,scope,split,audit)
    assert frame["readiness"]["ready"]
    assert len(frame["excluded"])==686
    assert all(len(frame["rows"][p])==525 and len({r["group"] for r in frame["rows"][p]})==41
               for p in POLICIES)
    cells, totals = {},{}
    for p in POLICIES:
        cells[p],totals[p] = select(frame["rows"][p],audit,budget)
    keys, readiness = known.support(cells,totals)
    summaries, groups, difference = {},{},None
    if all(x["passes"] for x in readiness.values()):
        groups = {p:known.aggregate(cells[p],keys) for p in POLICIES}
        resampled = known.previous.paired(groups,1351000,audit)
        summaries = resampled["summaries"]
        p,q = POLICIES
        ds = [a-b for a,b in zip(resampled["draws"][p],resampled["draws"][q],strict=True)]
        quantile = known.original.train.prior.oracle.quantile if audit else known.previous.np.quantile
        difference = dict(mean=summaries[p]["mean"]-summaries[q]["mean"],
                          low=float(quantile(ds,.025)),high=float(quantile(ds,.975)),draws=ds)
    return dict(outcome=decide(summaries,difference),summaries=summaries,difference=difference,
                support=readiness,groups=groups,
                cells=[dict(key=list(k),counts={p:known.total(cells[p][k]) for p in POLICIES}) for k in keys],
                exclusions=frame["excluded"],
                identities={p:[{k:r[k] for k in ("source_index","locus","page","group","fold","K")}
                               for r in frame["rows"][p]] for p in POLICIES})


def main(audit,preflight):
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    assert reg["sources"]=={SOURCE:DIGEST} and reg["passes_per_file"]==dict(producer=1,auditor=1)
    assert reg["policies"]==list(POLICIES)
    for path,digest in reg["bindings"].items():
        assert base.sha(path)==digest
    metadata = base.load("data/metadata/E1168_preregistration.json")
    assert metadata["sources"]==reg["sources"] and metadata["scope"]==reg["scope"]
    if preflight:
        print(f"{phase}: exact paired TRAIN frame and scope bound")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=reg["sources"],one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [],{}
    def budget():
        assert time.monotonic()-start<300
    try:
        split = base.load("data/metadata/folio_split.json")
        base.write(f"{OUT}/{phase}_source_started.json",dict(path=SOURCE,digest=DIGEST))
        consumed.append(SOURCE)
        packet = json.loads(prior.opened.archive.read_once(SOURCE,DIGEST))
        result = run(packet,reg["scope"],split,audit,budget)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"paired spacing concentration")
        output = f"{OUT}/{phase}.json.gz"
        base.write(output,result,True)
        outputs[output] = base.sha(output)
        budget()
        assert (ROOT/output).stat().st_size<=16*1024**2
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       summaries=result["summaries"],support=result["support"],outputs=outputs,
                       sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),outputs=outputs,sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
