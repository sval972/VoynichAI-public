"""Compare learned length-order laws on exact transition classes."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
import json
from math import fsum, log2, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1398 as previous

base, archive = previous.base, previous.archive
OUT = "results/E1399"
REG = "data/metadata/E1399_registration.json"
CLOSURE = "data/metadata/E1398_exposure_and_closure.json"
MODELS = ("trigram","position")
CONTRASTS = ("trigram_uniform","position_uniform","trigram_position")


def sources():
    seal = base.load(CLOSURE)
    assert seal["closed"] and seal["auditor"]["status"]=="AUDIT_PASS"
    return {phase:previous.sources()[phase] | seal[phase]["outputs"] for phase in ("producer","auditor")}


def events(seq):
    return ((a,b,c,int(i>=len(seq)//2)) for i,(a,b,c) in enumerate(zip(seq,seq[1:],seq[2:]),2))


def prepare(lengths,original,audit,budget):
    candidates,records,training = [],[],[]
    for row,ref in zip(lengths["lines"],original["records"],strict=True):
        budget()
        keys = ("source_index","locus","group","page","fold")
        assert all(row[k]==ref[k] for k in keys)
        identity = {k:row[k] for k in keys}
        status = ref["status"]
        if status=="UNSUPPORTED_UNIT":
            assert row["unsupported"]==ref["unsupported"]
            records.append(identity | dict(status=status,unsupported=row["unsupported"]))
            continue
        seq = tuple(row["lengths"][2:-1])
        assert all(1<=x<=64 for x in seq)
        if len(seq)<3:
            assert status=="SHORT_INTERIOR" and len(seq)==ref["interior_size"]
            records.append(identity | dict(status=status))
            continue
        training.append((row["fold"],seq))
        key = previous.paths.signature(seq)
        bounds,variants = previous.paths.spellings(key,audit)
        assert bounds==ref["bounds"] and len(variants)==ref["variants"]
        hist = Counter(str(previous.returns(s,audit)) for s in variants)
        assert dict(hist)==ref["histogram"]
        assert seq in variants if variants else status=="OVER_CAP"
        record = identity | dict(status="MUTABLE" if len(variants)>1 else "SINGLETON" if variants else status,
                                 variants=len(variants),bounds=bounds)
        records.append(record)
        if len(variants)>1:
            candidates.append((record,seq,variants))
    groups = len({r["group"] for r,_,_ in candidates})
    folds = sorted({r["fold"] for r,_,_ in candidates})
    support = dict(lines=len(records),mutable=len(candidates),groups=groups,folds=folds,
                   classes=dict(Counter(r["status"] for r in records)),
                   passes=len(candidates)>=30 and groups>=10 and folds==list(range(5)))
    return dict(support=support,records=records),candidates,training


def counts_for(training,audit):
    if audit:
        by_fold = {f:Counter(e for own,seq in training if own==f for e in events(seq)) for f in range(5)}
        total = sum(by_fold.values(),Counter())
        return {f:total-by_fold[f] for f in by_fold}
    return {f:Counter(e for own,seq in training if own!=f for e in events(seq)) for f in range(5)}


def ratio_law(events_count):
    baseline,tri,pos = (defaultdict(Counter) for _ in range(3))
    for (a,b,c,half),n in events_count.items():
        baseline[b][c] += n
        tri[a,b][c] += n
        pos[b,half][c] += n

    @lru_cache(maxsize=8192)
    def ratio(model,a,b,c,half):
        p = F(2*baseline[b][c]+1,2*baseline[b].total()+64)
        table = tri[a,b] if model=="trigram" else pos[b,half]
        return (table[c]+20*p)/((table.total()+20)*p)

    return ratio


def normalized(seq,variants,law,model,audit):
    position = variants.index(seq)
    if audit:
        weights = [prod((law(model,*e) for e in events(v)),start=F(1)) for v in variants]
        total = sum(weights,F())
        q = weights[position]/total
        assert 0<q<=1 and total>0
        return log2(q.numerator)-log2(q.denominator)
    logs = [fsum(log2(float(law(model,*e))) for e in events(v)) for v in variants]
    top = max(logs)
    denominator = fsum(2**(x-top) for x in logs)
    assert 1<=denominator<=len(variants)
    return logs[position]-top-log2(denominator)


def tied(value):
    return 0. if abs(value)<=1e-10 else value


def score(prepared,audit,seed,budget):
    record,queries,training = prepared
    tables = counts_for(training,audit)
    laws = {f:ratio_law(c) for f,c in tables.items()}
    groups = defaultdict(list)
    for r,seq,variants in queries:
        budget()
        a,b = [normalized(seq,variants,laws[r["fold"]],model,audit) for model in MODELS]
        zero = -log2(len(variants))
        gains = [tied(a-zero),tied(b-zero),tied(a-b)]
        assert abs(gains[0]-gains[1]-gains[2])<=3e-10
        r.update(log_probabilities=[a,b,zero],gains=gains)
        groups[r["group"]].append(gains)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {key:sampler([dict(group=g,glyphs=len(rs),gain_bits=tied(fsum(xs[j] for xs in rs)))
                 for g,rs in sorted(groups.items())],seed)["summary"] for j,key in enumerate(CONTRASTS)}
    return record | dict(summaries=summaries,fitting_events={str(f):t.total() for f,t in tables.items()})


def decision(views):
    def wins(key,sign):
        return all(sign*r[key]["mean"]>.02 and (r[key]["low"]>0 if sign==1 else r[key]["high"]<0) for r in views)

    if wins("trigram_uniform",1) and wins("trigram_position",1):
        return "TRIGRAM_WINS"
    if wins("position_uniform",1) and wins("trigram_position",-1):
        return "POSITION_WINS"
    if wins("trigram_uniform",-1) and wins("position_uniform",-1):
        return "UNIFORM_WINS"
    return "UNRESOLVED"


def evaluate(lengths,original,audit,budget):
    assert original["decisions"]==dict(literal="UNRESOLVED",grouped="UNRESOLVED")
    views = {v:{} for v in base.VIEWS}
    decisions = {}
    for j,rep in enumerate(previous.REPRESENTATIONS):
        prepared = {v:prepare(lengths["views"][v][rep],original["views"][v][rep],audit,budget) for v in base.VIEWS}
        if not all(p[0]["support"]["passes"] for p in prepared.values()):
            for v,p in prepared.items():
                views[v][rep] = p[0]
            decisions[rep] = "UNASSESSABLE_SUPPORT"
            continue
        for i,(v,p) in enumerate(prepared.items()):
            views[v][rep] = score(p,audit,1399000+2*j+i,budget)
        decisions[rep] = decision([r[rep]["summaries"] for r in views.values()])
    return dict(outcome=decisions["literal"],decisions=decisions,views=views)


def selfcheck(audit):
    first = (2,4,2,5,2,4,2)
    second = (2,5,2,4,2,4,2)
    _,variants = previous.paths.spellings(previous.paths.signature(first),audit)
    assert first in variants and second in variants
    fixed = [prod((F(a+1,a+b+2) for a,b in zip(seq,seq[1:])),start=F(1)) for seq in variants]
    assert len(set(fixed))==1
    no_evidence = ratio_law(Counter())
    assert abs(normalized(first,variants,no_evidence,"trigram",audit)+log2(len(variants)))<1e-12
    tri = ratio_law(Counter(e for _ in range(40) for e in events(first)))
    pos = ratio_law(Counter(e for _ in range(40) for e in events(second)))
    assert normalized(first,variants,tri,"trigram",audit)>normalized(second,variants,tri,"trigram",audit)
    assert normalized(second,variants,pos,"position",audit)>normalized(first,variants,pos,"position",audit)
    assert counts_for([(0,first),(1,second)],audit)[0]==Counter(events(second))
    assert abs(fsum(2**normalized(s,variants,tri,"trigram",audit) for s in variants)-1)<1e-12


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed==sources()[phase] and all(base.sha(p)==h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: exact path normalization, off-fold counts and planted order preferences passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start,consumed = time.monotonic(),[]
    cap = 4*1024**2

    def budget():
        assert time.monotonic()-start<90

    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(n):
                budget()
                path = f"results/E{n}/{phase}.json.gz"
                assert path in allowed and path not in consumed
                journal.write(json.dumps(dict(path=path,digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path,allowed[path],cap=cap))

            result = evaluate(read(1397),read(1398),audit,budget)
        budget()
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"conditional length order")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<cap
        base.write(output,result,True)
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],decisions=result["decisions"],
                       views={v:{rep:{k:d[k] for k in ("support","summaries","fitting_events") if k in d}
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
