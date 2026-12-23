"""Compare Currier-conditional equality patterns at supplied length and line role."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from math import fsum, log2, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics.observed_crib_recovery import canonical_pattern
from tools import E1387 as previous

base, archive = previous.base, previous.archive
META, LABELS = previous.META, previous.LABELS
OUT = "results/E1392"
REG = "data/metadata/E1392_registration.json"
REPRESENTATIONS = ("literal", "grouped")
VOCAB = dict(literal=len(base.ALPHABET),grouped=len(base.UNITS))
METRICS = ("pattern", "distinct", "within_distinct")


def pattern(word,audit):
    if not audit:
        return canonical_pattern(word)
    first = [word.index(x) for x in word]
    ranks = {i:k for k,i in enumerate(sorted(set(first)))}
    return tuple(ranks[i] for i in first)


@lru_cache(maxsize=None)
def stirling(n,k):
    if not 0 <= k <= n:
        return 0
    if n == 0:
        return 1
    return k*stirling(n-1,k)+stirling(n-1,k-1)


@lru_cache(maxsize=None)
def mass(v,n,k):
    assert 1 <= k <= min(n,v)
    return F(prod(range(v-k+1,v+1)),v**n)


def role(i,n):
    return "FIRST" if i==0 else "SECOND" if i==1 else "LAST" if i==n-1 else "INTERIOR"


def prepare(frame,labels,audit):
    rows = {rep:[] for rep in REPRESENTATIONS}
    lines = {}
    for r in frame:
        sid = r["source_index"]
        words = r["line"].split(" ")
        label = labels[r["group"]]
        identity = {k:r[k] for k in ("source_index","locus","group","page","fold")}
        line = identity | dict(label=label,words=len(words),unsupported_grouped=[],excluded_cells={rep:[] for rep in rows})
        lines[sid] = line
        for i,w in enumerate(words):
            grouped = base.segment(w,audit)
            if grouped is None:
                line["unsupported_grouped"].append(i)
            if label not in LABELS:
                continue
            for rep,units in (("literal",w),("grouped",grouped)):
                if units is not None:
                    p = pattern(units,audit)
                    rows[rep].append((sid,i,r["group"],r["fold"],label,(role(i,len(words)),len(units)),p))
    assert len(lines) == len(frame)
    assert len(rows["literal"]) == sum(r["words"] for r in lines.values() if r["label"] in LABELS)
    assert len(rows["literal"])-len(rows["grouped"]) == sum(len(r["unsupported_grouped"]) for r in lines.values() if r["label"] in LABELS)
    return rows,lines


def tables(rows,audit):
    if audit:
        all_counts = Counter((label,cell,p) for _,_,_,_,label,cell,p in rows)
        return {f:all_counts-Counter((label,cell,p) for _,_,_,own,label,cell,p in rows if own==f) for f in range(5)}
    return {f:Counter((label,cell,p) for _,_,_,own,label,cell,p in rows if own!=f) for f in range(5)}


def fitting(rows,lines,rep,audit):
    counts = tables(rows,audit)
    coarse, totals = {},{}
    for f,t in counts.items():
        coarse[f],totals[f] = Counter(),Counter()
        for (label,cell,p),n in t.items():
            coarse[f][label,cell,1+max(p)] += n
            totals[f][label,cell] += n
    admitted = []
    for row in rows:
        sid,i,_,f,_,cell,_ = row
        if min(totals[f][label,cell] for label in LABELS) >= 20:
            admitted.append(row)
        else:
            lines[sid]["excluded_cells"][rep].append(i)
    info = {}
    for label in LABELS:
        members = [r for r in admitted if r[4]==label]
        info[label] = dict(words=len(members),groups=len({r[2] for r in members}),folds=len({r[3] for r in members}))
    passes = all(s["words"]>=300 and s["groups"]>=8 and s["folds"]>=4 for s in info.values())
    return dict(passes=passes,cohorts=info,eligible_words=len(rows),scored_words=len(admitted)),admitted,counts,coarse,totals


def ratio(own,pool,n_own,n_pool,prior,audit):
    if audit:
        return (F(20)+own*(n_pool+1)/(pool+prior))/(n_own+20)
    pooled = (pool+prior)/(n_pool+1)
    labeled = (own+20*pooled)/(n_own+20)
    return labeled/pooled


def score(rep,prepared,audit,seed):
    support,rows,counts,coarse,totals = prepared
    group_scores = defaultdict(lambda:[[],[],[]])
    group_labels = {}
    for _,_,g,f,label,cell,p in rows:
        group_labels[g] = label
        n_own = totals[f][label,cell]
        n_pool = sum(totals[f][l,cell] for l in LABELS)
        n,k = cell[1],1+max(p)
        prior = mass(VOCAB[rep],n,k)
        r1 = ratio(counts[f][label,cell,p],sum(counts[f][l,cell,p] for l in LABELS),n_own,n_pool,prior,audit)
        r2 = ratio(coarse[f][label,cell,k],sum(coarse[f][l,cell,k] for l in LABELS),n_own,n_pool,prior*stirling(n,k),audit)
        for out,value in zip(group_scores[g],(r1,r2,r1/r2),strict=True):
            out.append(log2(float(value)))
    ledgers = {g:dict(label=group_labels[g],words=len(rs[0]),totals=[fsum(x) for x in rs]) for g,rs in sorted(group_scores.items())}
    assert sum(r["words"] for r in ledgers.values()) == support["scored_words"]
    assert all(abs(r["totals"][0]-fsum(r["totals"][1:]))<1e-9 for r in ledgers.values())
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m:sampler([dict(group=g,glyphs=r["words"],gain_bits=r["totals"][i])
                 for g,r in ledgers.items()],seed)["summary"] for i,m in enumerate(METRICS)}
    class_means = {}
    for label in LABELS:
        class_rows = [r for r in ledgers.values() if r["label"]==label]
        class_means[label] = {m:fsum(r["totals"][i]/r["words"] for r in class_rows)/len(class_rows) for i,m in enumerate(METRICS)}
    return dict(support=support,groups=ledgers,summaries=summaries,cohort_means=class_means)


def evaluate(read,audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    meta = read(META)
    prepared,views = {},{}
    for v in base.VIEWS:
        frame = read(f"results/E1165/v1/{v}/frame.json.gz")
        base.validate_frame(frame,split,folds,base.ALPHABET)
        labels = previous.annotation.labels(meta,v,split,folds)
        rows,lines = prepare(frame,labels,audit)
        prepared[v] = {rep:fitting(rs,lines,rep,audit) for rep,rs in rows.items()}
        views[v] = dict(identities=list(lines.values()),representations={rep:dict(support=p[0]) for rep,p in prepared[v].items()})
    if not all(p[0]["passes"] for d in prepared.values() for p in d.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views=views,decisions={})
    for i,v in enumerate(base.VIEWS):
        views[v]["representations"] = {rep:score(rep,prepared[v][rep],audit,1392000+2*j+i)
                                      for j,rep in enumerate(REPRESENTATIONS)}
    decisions = {}
    for rep in REPRESENTATIONS:
        values = [d["representations"][rep]["summaries"]["pattern"] for d in views.values()]
        decisions[rep] = all(s["mean"]>.02 and s["low"]>0 for s in values)
    outcome = "LITERAL_AND_GROUPED_SEPARATION" if all(decisions.values()) else "LITERAL_SEPARATION" if decisions["literal"] else "UNRESOLVED"
    return dict(outcome=outcome,views=views,decisions=decisions)


def selfcheck(audit):
    assert pattern("abaca",audit) == (0,1,0,2,0) == pattern("xyxzx",audit)
    p = Counter(pattern(w,audit) for w in product("abc",repeat=4))
    assert sum(mass(3,4,1+max(key)) for key in p) == 1
    for k in range(1,4):
        assert sum(v for key,v in p.items() if max(key)+1==k) == stirling(4,k)*mass(3,4,k)*3**4
    assert ratio(3,5,12,25,F(1,4),audit) == ratio(3,5,12,25,F(1,4),not audit)
    assert ratio(8,8,8,16,F(1,2),audit)>1>ratio(0,8,8,16,F(1,2),audit)
    assert ratio(0,0,0,0,F(1,2),audit) == 1


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed == previous.sources() and all(base.sha(p)==h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: normalized pattern prior, renaming invariance and planted cohort fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start, consumed = time.monotonic(), []
    cap = 4*1024**2
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=path,digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                if path == META:
                    with (ROOT/path).open("rb") as source:
                        blob = source.read(cap+1)
                    assert len(blob)<=cap and sha256(blob).hexdigest()==allowed[path]
                else:
                    blob = archive.read_once(path,allowed[path],cap=cap)
                return json.loads(blob)

            result = evaluate(read,audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p:base.sha(p)}
            base.near(result,base.readgz(p),"Currier equality patterns")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < cap
        base.write(output,result,True)
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],decisions=result["decisions"],
                       views={v:{rep:{k:d[k] for k in ("support","summaries","cohort_means") if k in d}
                                 for rep,d in view["representations"].items()} for v,view in result["views"].items()},
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
