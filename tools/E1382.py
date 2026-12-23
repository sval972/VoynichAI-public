"""Measure line clustering of one-substitution pairs absent from fitting lines."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
import json
from math import comb, fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1369 as prior

base,archive,old = prior.base,prior.archive,prior.old
VIEWS = prior.VIEWS
OUT = "results/E1382"
REG = "data/metadata/E1382_registration.json"
CLASSES = ("seen","recombined","unfamiliar")


def pair(a,b):
    return (a,b) if a<b else (b,a)


def related(a,b):
    return len(a)==len(b) and sum(x!=y for x,y in zip(a,b))==1


def observed_pairs(words,index,audit):
    if audit:
        return Counter(pair(a,b) for a,b in combinations(words,2) if related(a,b))
    counts = Counter(words)
    return Counter({(a,b):counts[a]*counts[b] for a in counts for b in index[a]
                    if a<b and b in counts})


def label(edge,words,edges):
    if edge in edges:
        assert all(w in words for w in edge)
        return "seen"
    return "recombined" if all(w in words for w in edge) else "unfamiliar"


def fit_sets(records,audit):
    if not audit:
        fits = {}
        for f in range(5):
            tails = [r["words"] for r in records if r["fold"]!=f]
            words = {w for tail in tails for w in tail}
            index = prior.neighbor_index(words,False)
            edges = {ab for tail in tails for ab in observed_pairs(tail,index,False)}
            fits[f] = words,edges
        return fits
    types,edges = defaultdict(set),defaultdict(set)
    for r in records:
        f,tail = r["fold"],r["words"]
        for w in tail:
            types[w].add(f)
        for ab in observed_pairs(tail,None,True):
            edges[ab].add(f)
    return {f:({w for w,fs in types.items() if fs-{f}},
               {ab for ab,fs in edges.items() if fs-{f}}) for f in range(5)}


def summarize_group(lines,fit,audit):
    pool = Counter(w for words in lines for w in words)
    index = prior.neighbor_index(set(pool),audit)
    counts_by_length = Counter()
    for w,n in pool.items():
        counts_by_length[len(w)] += n
    slots,observed = Counter(),Counter()
    for words in lines:
        for n,k in Counter(map(len,words)).items():
            slots[n] += comb(k,2)
        for ab,k in observed_pairs(words,index,audit).items():
            observed[label(ab,*fit)] += k
    numerators = defaultdict(Counter)
    for a,neighbors in index.items():
        for b in neighbors:
            if a<b:
                numerators[len(a)][label((a,b),*fit)] += pool[a]*pool[b]
    expected = dict.fromkeys(CLASSES,F())
    for n,k in slots.items():
        denom = comb(counts_by_length[n],2)
        assert sum(numerators[n].values())<=denom
        if k:
            assert denom>=k
            for c in CLASSES:
                expected[c] += F(k*numerators[n][c],denom)
    denom = slots.total()
    assert sum(observed.values())<=denom and sum(expected.values())<=denom
    return dict(pairs=denom,observed={c:observed[c] for c in CLASSES},
                expected={c:str(expected[c]) for c in CLASSES})


def prepare(frame,split,folds,v,audit):
    ids = [old.u.admit(r,split) for r in frame]
    assert len(ids)==len({r["source_index"] for r in ids})==len({r["locus"] for r in ids})
    assert (len(ids),len({r["group"] for r in ids}))==((682,43) if v=="ZL_EVA" else (1575,45))
    records = [dict(group=r["group"],fold=r["fold"],words=old.u.words(r["line"])[1:]) for r in frame]
    assert all(r["fold"]==folds[r["group"]] for r in records)
    fit = fit_sets(records,audit)
    groups = defaultdict(list)
    for r in records:
        groups[r["group"]].append(r["words"])
    data = {g:summarize_group(tails,fit[folds[g]],audit) for g,tails in sorted(groups.items())}
    pairs = sum(r["pairs"] for r in data.values())
    exp = [F(r["expected"]["recombined"]) for r in data.values()]
    support = dict(lines=len(ids),groups=len(data),pairs=pairs,expected=str(sum(exp,F())),
                   supported_groups=sum(x>0 for x in exp),zero_groups=sum(r["pairs"]==0 for r in data.values()))
    support["passes"] = pairs>=1000 and sum(exp,F())>=20 and support["supported_groups"]>=20
    return dict(identities=ids,groups=data,support=support,
                fit_sizes={str(f):[len(a),len(b)] for f,(a,b) in fit.items()})


def score(groups,audit,seed):
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for c in (*CLASSES,"total"):
        selected = CLASSES if c=="total" else (c,)
        rows = []
        for g,r in sorted(groups.items()):
            if r["pairs"]:
                observed = sum(r["observed"][k] for k in selected)
                expected = sum((F(r["expected"][k]) for k in selected),F())
                rows.append(dict(group=g,glyphs=r["pairs"],gain_bits=float(1000*(observed-expected))))
        summaries[c] = sampler(rows,seed)["summary"]
    for x in ("mean","pooled"):
        assert abs(summaries["total"][x]-fsum(summaries[c][x] for c in CLASSES))<1e-10
    return summaries


def run(read,audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {v:prepare(read(f"results/E1165/v1/{v}/frame.json.gz"),split,folds,v,audit) for v in VIEWS}
    if not all(r["support"]["passes"] for r in views.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views=views,summaries={})
    summaries = {v:score(r["groups"],audit,1382000+i) for i,(v,r) in enumerate(views.items())}
    vals = [r["recombined"] for r in summaries.values()]
    outcome = "UNRESOLVED"
    if all(r["mean"]>5 and r["low"]>0 for r in vals):
        outcome = "RECOMBINED_CONCENTRATION"
    elif all(r["mean"]<-5 and r["high"]<0 for r in vals):
        outcome = "RECOMBINED_AVOIDANCE"
    elif all(r["low"]>=-5 and r["high"]<=5 for r in vals):
        outcome = "SMALL_RECOMBINED_RESIDUAL"
    return dict(outcome=outcome,views=views,summaries=summaries)


def selfcheck(audit):
    off = [dict(fold=0,words=["cat","bat","cat"]),dict(fold=1,words=["cot","cot"]),
           dict(fold=2,words=["dog"])]
    fit = fit_sets(off,audit)
    assert fit[3]==({"cat","bat","cot","dog"},{("bat","cat")})
    assert label(("cat","cot"),*fit[3])=="recombined"
    assert label(("cat","hat"),*fit[3])=="unfamiliar"
    assert ("bat","cat") not in fit[0][1]
    row = summarize_group([["cat","bat","cat"],["cot","hat"]],fit[3],audit)
    assert row["pairs"]==4 and row["observed"]==dict(seen=2,recombined=0,unfamiliar=0)
    assert row["expected"]==dict(seen="4/5",recombined="4/5",unfamiliar="6/5")


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed==prior.sources() and len(allowed)==2
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    if preflight:
        print(f"{phase}: off-fold co-occurrence and exact pool fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start = time.monotonic()
    consumed = []
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(p):
                assert p in allowed and p not in consumed and time.monotonic()-start<90
                journal.write(json.dumps(dict(path=p,digest=allowed[p]))+"\n")
                journal.flush()
                consumed.append(p)
                return json.loads(archive.read_once(p,allowed[p],cap=4*1024**2))
            result = run(read,audit)
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"novel substitution pairs")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<4*1024**2
        base.write(output,result,True)
        assert time.monotonic()-start<90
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
