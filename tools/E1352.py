"""Measure concentration among common glyph spans in paired spacing views."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate, combinations
import json
from math import comb
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1351 as source

base, prior = source.base, source.prior
POLICIES, SOURCE, DIGEST = source.POLICIES, source.SOURCE, source.DIGEST
REG = "data/metadata/E1352_registration.json"
OUT = "results/E1352"


def spans(words,audit):
    out = {}
    if audit:
        ends = list(accumulate(map(len,words),initial=0))
        positions = zip(ends[:-1],ends[1:],strict=True)
    else:
        def walk():
            start = 0
            for w in words:
                end = start+len(w)
                yield start,end
                start = end
        positions = walk()
    for i,(w,(a,b)) in enumerate(zip(words,positions,strict=True)):
        out[a,b] = w,source.role(i,len(words))
    assert len(out)==len(words)
    return out


def align(frame,audit,budget):
    records, pool = [],defaultdict(Counter)
    for a,b in zip(*(frame["rows"][p] for p in POLICIES),strict=True):
        budget()
        assert all(a[k]==b[k] for k in ("locus","page","group","fold"))
        words = [r["line"].split(" ") for r in (a,b)]
        assert "".join(words[0])=="".join(words[1])
        views = [spans(w,audit) for w in words]
        common = sorted(set(views[0])&set(views[1]))
        stable = [views[0][k] for k in common]
        assert stable==[views[1][k] for k in common]
        for w,role in stable:
            pool[a["group"],len(w),role][w] += 1
        all_pairs = []
        for v in words:
            q = source.direct_count(v)
            all_pairs.append([sum(x[i] for x in q.values()) for i in (0,1)])
        identity = {k:a[k] for k in ("locus","page","group","fold")}
        identity.update(source_indices=[a["source_index"],b["source_index"]],
                        word_counts=list(map(len,words)),stable_spans=[list(k) for k in common],
                        same_length_pairs=all_pairs)
        records.append((identity,stable))
    return records,pool


def stable_counts(words,audit):
    if audit:
        c = defaultdict(lambda:[0,0])
        for (x,a),(y,b) in combinations(words,2):
            if len(x)==len(y):
                q = c[len(x),a,b]
                q[0] += 1
                q[1] += x==y
        return c
    bins = defaultdict(lambda:defaultdict(Counter))
    for w,role in words:
        bins[len(w)][role][w] += 1
    return source.within_count(bins)


def measure(records,pools,audit,budget):
    groups = defaultdict(lambda:[0,0,Fraction(),0])
    ledger = []
    for identity,words in records:
        budget()
        g = identity["group"]
        n = seen = variable = 0
        expected = Fraction()
        for (length,a,b),(trials,hits) in stable_counts(words,audit).items():
            p = source.pool_probability(pools[g,length,a],pools[g,length,b],a==b,audit)
            n += trials
            seen += hits
            expected += trials*p
            variable += trials if 0<p<1 else 0
        full = identity["same_length_pairs"]
        assert all(t>=n and h>=seen and h-seen<=t-n for t,h in full)
        ledger.append(dict(identity,stable_pairs=n,stable_matches=seen,stable_expected=str(expected),
                           variable_pairs=variable,affected_pairs=[[t-n,h-seen] for t,h in full]))
        for i,x in enumerate((n,seen,expected,variable)):
            groups[g][i] += x
    numeric = {g:dict(pairs=n,matches=y,expected=str(e),variable=v) for g,(n,y,e,v) in sorted(groups.items())}
    return numeric,ledger


def decide(s):
    if not s:
        return "UNASSESSABLE_STABLE_SPANS"
    if s["mean"]>5 and s["low"]>0:
        return "STABLE_SPAN_CONCENTRATION_POSITIVE"
    if s["mean"]<-5 and s["high"]<0:
        return "STABLE_SPAN_CONCENTRATION_NEGATIVE"
    if s["low"]>=-5 and s["high"]<=5:
        return "STABLE_SPAN_CONCENTRATION_WITHIN_ZERO_MARGIN"
    return "UNRESOLVED"


def run(packet,scope,split,audit,budget):
    frame = prior.layout.project(packet,scope,split,audit)
    assert frame["readiness"]["ready"] and len(frame["excluded"])==686
    records,pools = align(frame,audit,budget)
    groups,ledger = measure(records,pools,audit,budget)
    n = sum(g["pairs"] for g in groups.values())
    v = sum(g["variable"] for g in groups.values())
    ng = sum(g["pairs"]>0 for g in groups.values())
    vg = sum(g["variable"]>0 for g in groups.values())
    support = dict(lines=len(ledger),all_groups=len(groups),stable_words=sum(len(r["stable_spans"]) for r in ledger),
                   pairs=n,groups=ng,variable_pairs=v,variable_groups=vg,
                   passes=n>=500 and ng>=20 and v>=200 and vg>=15)
    summary = {}
    resamples = None
    if support["passes"]:
        data = [dict(group=g,glyphs=r["pairs"],
                     gain_bits=float(1000*(r["matches"]-Fraction(r["expected"]))))
                for g,r in groups.items() if r["pairs"]]
        sampler = base.reference_bootstrap if audit else base.bootstrap
        resamples = sampler(data,1352000)
        summary = resamples["summary"]
    return dict(outcome=decide(summary),summaries=summary,support=support,groups=groups,
                ledger=ledger,exclusions=frame["excluded"],resamples=resamples)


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
            base.near(result,base.readgz(p),"stable-span concentration")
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
