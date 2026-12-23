"""Predict unordered length compositions at exact word and glyph counts."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from math import factorial, fsum, log2, prod
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1386 as annotation, E1397 as lengths

base, archive = lengths.base, lengths.archive
LABELS, META = annotation.LABELS, annotation.META
OUT = "results/E1401"
REG = "data/metadata/E1401_registration.json"
CLOSURE = "data/metadata/E1397_exposure_and_closure.json"
METRICS = ("own_common","own_other","joint","extent")


def sources():
    seal = base.load(CLOSURE)
    assert seal["closed"] and seal["auditor"]["status"]=="AUDIT_PASS"
    digest = base.load("data/metadata/E1317_registration.json")["sources"]["producer"][META]
    return {phase:seal[phase]["outputs"] | {META:digest} for phase in ("producer","auditor")}


def prepare(data,labels,joins):
    records,queries = [],[]
    for row in data["lines"]:
        identity = {k:row[k] for k in ("source_index","locus","page","group","fold")}
        assert all(joins[row["source_index"]][k]==v for k,v in identity.items())
        label = labels[row["group"]]
        r = identity | dict(label=label)
        if "unsupported" in row:
            r.update(status="UNSUPPORTED_UNIT",unsupported=row["unsupported"])
        elif label is None:
            r["status"] = "UNKNOWN_OR_MIXED"
        else:
            ns = row["lengths"]
            assert len(ns)>=3 and all(1<=x<=64 for x in ns)
            r.update(status="ELIGIBLE",words=len(ns),glyphs=sum(ns))
            queries.append((r,ns))
        records.append(r)
    assert len(records)==len(joins) and len({r["source_index"] for r in records})==len(joins)
    assert len(records)==data["support"]["lines"]
    fit = {str(f):{label:sum(r["words"] for r,_ in queries if r["fold"]!=f and r["label"]==label)
                    for label in LABELS} for f in range(5)}
    classes = {label:dict(lines=sum(r["label"]==label for r,_ in queries),
                         groups=len({r["group"] for r,_ in queries if r["label"]==label})) for label in LABELS}
    folds = sorted({r["fold"] for r,_ in queries})
    passed = all(x["lines"]>=50 and x["groups"]>=8 for x in classes.values()) and folds==list(range(5))
    passed = passed and all(n>=200 for row in fit.values() for n in row.values())
    support = dict(lines=len(records),scored_lines=len(queries),cohorts=classes,folds=folds,fitting_words=fit,passes=passed)
    return dict(support=support,records=records),queries


def fit_counts(queries,audit):
    if audit:
        total = {label:Counter(x for r,ns in queries if r["label"]==label for x in ns) for label in LABELS}
        return {f:{label:total[label]-Counter(x for r,ns in queries if r["fold"]==f and r["label"]==label for x in ns)
                    for label in LABELS} for f in range(5)}
    return {f:{label:Counter(x for r,ns in queries if r["fold"]!=f and r["label"]==label for x in ns)
                for label in LABELS} for f in range(5)}


def powers(weights,ks,max_excess,audit):
    """Coefficients indexed by G-K, since every word uses at least one glyph."""
    current = [1] if audit else np.ones(1)
    if not audit:
        probabilities = np.array(weights,dtype=float)/sum(weights)
    rows = {}
    for k in range(1,max(ks)+1):
        if audit:
            previous = current
            current = [0]*min(max_excess+1,len(previous)+len(weights)-1)
            for i,x in enumerate(previous):
                for j,w in enumerate(weights[:len(current)-i]):
                    current[i+j] += x*w
        else:
            current = np.convolve(current,probabilities)[:max_excess+1]
        if k in ks:
            rows[k] = current
    return rows


def components(hist,weights,coefficient,audit):
    k = hist.total()
    multiplicity = factorial(k)//prod(factorial(n) for n in hist.values())
    log_count = log2(sum(weights))
    if audit:
        numerator = multiplicity*prod(weights[n-1]**count for n,count in hist.items())
        conditional = F(numerator,coefficient)
        assert 0<conditional<=1
        extent = log2(coefficient)-k*log_count
        joint = log2(numerator)-k*log_count
        gain = log2(conditional.numerator)-log2(conditional.denominator)
    else:
        extent = log2(float(coefficient))
        joint = log2(multiplicity)+fsum(n*(log2(weights[l-1])-log_count) for l,n in hist.items())
        gain = joint-extent
    assert gain<=1e-10 and extent<=1e-10 and abs(joint-extent-gain)<1e-9
    return gain,joint,extent


def tied(x):
    return 0. if abs(x)<=1e-12 else x


def score(prepared,audit,seed,budget):
    view,queries = prepared
    fitted = fit_counts(queries,audit)
    groups = defaultdict(list)
    labels = {}
    for f,fit in fitted.items():
        budget()
        assert {label:t.total() for label,t in fit.items()}==view["support"]["fitting_words"][str(f)]
        local = [(r,ns) for r,ns in queries if r["fold"]==f]
        ks = {r["words"] for r,_ in local}
        maximum = max(r["glyphs"]-r["words"] for r,_ in local)
        fit["COMMON"] = sum(fit.values(),Counter())
        weights = {label:[2*t[n]+1 for n in range(1,65)] for label,t in fit.items()}
        coeffs = {label:powers(w,ks,maximum,audit) for label,w in weights.items()}
        for row,ns in local:
            k,m = row["words"],row["glyphs"]-row["words"]
            label,group = row["label"],row["group"]
            other = "A" if label=="B" else "B"
            hist = Counter(ns)
            own,wrong,common = [components(hist,weights[l],coeffs[l][k][m],audit) for l in (label,other,"COMMON")]
            deltas = [tied(own[0]-common[0]),tied(own[0]-wrong[0]),tied(own[1]-common[1]),tied(own[2]-common[2])]
            assert abs(deltas[0]-deltas[2]+deltas[3])<1e-9
            row.update(gains=deltas)
            groups[group].append((k,deltas))
            labels[group] = label
    sampler = base.reference_bootstrap if audit else base.bootstrap
    ledgers = {g:dict(words=sum(k for k,_ in rows),totals=[tied(fsum(v[i] for _,v in rows)) for i in range(len(METRICS))])
               for g,rows in sorted(groups.items())}
    summaries = {m:sampler([dict(group=g,glyphs=r["words"],gain_bits=r["totals"][i]) for g,r in ledgers.items()],seed)["summary"]
                 for i,m in enumerate(METRICS)}
    cohort = {}
    for label in LABELS:
        rows = [r for g,r in ledgers.items() if labels[g]==label]
        cohort[label] = {m:fsum(r["totals"][i]/r["words"] for r in rows)/len(rows) for i,m in enumerate(METRICS)}
    assert abs(summaries["own_common"]["mean"]-summaries["joint"]["mean"]+summaries["extent"]["mean"])<1e-9
    return view | dict(summaries=summaries,cohort_means=cohort,metrics=list(METRICS),group_scores=ledgers)


def decision(values):
    if all(s[k]["mean"]>.01 and s[k]["low"]>0 for s in values for k in ("own_common","own_other")):
        return "COHORT_GAIN"
    if all(s["own_common"]["low"]>=-.01 and s["own_common"]["high"]<=.01 for s in values):
        return "SMALL_COMMON_GAP"
    return "UNRESOLVED"


def evaluate(data,meta,audit,budget):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    annotations = {v:annotation.labels(meta,v,split,folds) for v in base.VIEWS}
    joins = {v:{r["source_index"]:r for r in meta["joins"] if r["view"]==v} for v in base.VIEWS}
    views,decisions = {v:{} for v in base.VIEWS},{}
    for j,rep in enumerate(lengths.REPRESENTATIONS):
        prepared = {v:prepare(data["views"][v][rep],annotations[v],joins[v]) for v in base.VIEWS}
        if not all(p[0]["support"]["passes"] for p in prepared.values()):
            for v,p in prepared.items():
                views[v][rep] = p[0]
            decisions[rep] = "UNASSESSABLE_SUPPORT"
            continue
        for i,(v,p) in enumerate(prepared.items()):
            views[v][rep] = score(p,audit,1401000+2*j+i,budget)
        decisions[rep] = decision([d[rep]["summaries"] for d in views.values()])
    return dict(outcome=decisions["literal"],views=views,decisions=decisions)


def selfcheck(audit):
    def mass(ns,w):
        k,m = len(ns),sum(ns)-len(ns)
        return components(Counter(ns),w,powers(w,{k},m,audit)[k][m],audit)[0]

    w = [2,1,2]
    for k,g in ((2,4),(3,6),(3,4)):
        bags = {tuple(sorted(s)) for s in product(range(1,4),repeat=k) if sum(s)==g}
        assert abs(fsum(2**mass(s,w) for s in bags)-1)<1e-12
        for s in bags:
            assert abs(mass(s,w)-mass(s,[x*2**j for j,x in enumerate(w)]))<1e-12
    assert mass((1,3),w)>mass((1,3),[1,3,1])
    assert fit_counts([(dict(label="A",fold=0),[1]),(dict(label="A",fold=1),[2])],audit)[0]["A"]=={2:1}


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed==sources()[phase] and all(base.sha(p)==h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: exact composition normalization, tilt cancellation and fold isolation passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start,consumed = time.monotonic(),[]
    cap = 4*1024**2

    def budget():
        assert time.monotonic()-start<90

    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(path):
                budget()
                assert path in allowed and path not in consumed
                journal.write(json.dumps(dict(path=path,digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                if path==META:
                    with (ROOT/path).open("rb") as source:
                        blob = source.read(cap+1)
                    assert len(blob)<=cap and sha256(blob).hexdigest()==allowed[path]
                else:
                    blob = archive.read_once(path,allowed[path],cap=cap)
                return json.loads(blob)

            result = evaluate(read(f"results/E1397/{phase}.json.gz"),read(META),audit,budget)
        budget()
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"conditional Currier length composition")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<cap
        base.write(output,result,True)
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],decisions=result["decisions"],
                       views={v:{rep:{k:d[k] for k in ("support","summaries","cohort_means") if k in d}
                                 for rep,d in reps.items()} for v,reps in result["views"].items()},
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
