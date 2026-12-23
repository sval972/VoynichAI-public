"""Measure one-edit tail adjacency in sealed conditional composition cohorts."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations, product
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1354 as prior

base, archive, old = prior.base, prior.archive, prior.old
OUT = "results/E1367"
REG = "data/metadata/E1367_registration.json"
METRICS = ("raw","inventory","residual")


@lru_cache(maxsize=32768)
def edit(a,b,audit):
    if a==b or abs(len(a)-len(b))>1:
        return False
    if audit:
        previous = list(range(len(b)+1))
        for i,x in enumerate(a,1):
            current = [i]
            for j,y in enumerate(b,1):
                current.append(min(current[-1]+1,previous[j]+1,previous[j-1]+int(x!=y)))
            previous = current
        return previous[-1]==1
    if len(a)==len(b):
        return sum(x!=y for x,y in zip(a,b))==1
    if len(a)>len(b):
        a,b = b,a
    first = next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),len(a))
    return a[first:]==b[first+1:]


def line_counts(words,audit):
    tail = words[1:]
    pairs = list(zip(tail,tail[1:]))
    raw = sum(edit(a,b,audit) for a,b in pairs)
    bins = defaultdict(list)
    for w in tail:
        bins[len(w)].append(w)
    lengths = Counter(tuple(sorted((len(a),len(b)))) for a,b in pairs)
    expected = Fraction()
    for (a,b),n in lengths.items():
        if b-a>1:
            continue
        left,right = bins[a],bins[b]
        if a==b:
            if audit:
                hits = sum(edit(x,y,True) for i,x in enumerate(left) for j,y in enumerate(left) if i!=j)
            else:
                hits = 2*sum(edit(x,y,False) for x,y in combinations(left,2))
            possibilities = len(left)*(len(left)-1)
        else:
            hits = sum(edit(x,y,audit) for x,y in product(left,right))
            possibilities = len(left)*len(right)
        expected += n*Fraction(hits,possibilities)
    assert 0<=expected<=len(pairs) and 0<=raw<=len(pairs)
    return len(pairs),raw,expected


def cohort(lines,audit):
    groups = defaultdict(lambda:[0,0,Fraction(),0])
    for g,words in lines:
        n,raw,expected = line_counts(words,audit)
        row = groups[g]
        row[0] += n
        row[1] += raw
        row[2] += expected
        row[3] += 1
    output = {}
    for g,(pairs,raw,ref,n) in sorted(groups.items()):
        output[g] = dict(lines=n,pairs=pairs,raw=raw,inventory=str(ref),
                         residual=str(1000*(raw-ref)/pairs))
    scores = dict(raw=fsum(1000*r["raw"]/r["pairs"] for r in output.values())/len(output),
                  inventory=fsum(float(1000*Fraction(r["inventory"])/r["pairs"]) for r in output.values())/len(output),
                  residual=fsum(float(Fraction(r["residual"])) for r in output.values())/len(output))
    assert abs(scores["raw"]-scores["inventory"]-scores["residual"])<1e-10
    return dict(groups=output,**scores)


def decide(summaries):
    rs = [s["residual"] for s in summaries.values()]
    if all(r["observed"]>r["high"] and r["observed"]-r["median"]>1 for r in rs):
        return "CONDITIONAL_UNDER"
    if all(r["observed"]<r["low"] and r["median"]-r["observed"]>1 for r in rs):
        return "CONDITIONAL_OVER"
    if all(r["low"]<=r["observed"]<=r["high"] and abs(r["observed"]-r["median"])<=1 for r in rs):
        return "RESIDUAL_RETAINED"
    return "UNRESOLVED"


def run(audit,read,budget):
    split = base.load("data/metadata/folio_split.json")
    observations, results, identities, support = {},{},{},{}
    total = 0
    for i,v in enumerate(prior.VIEWS):
        frame = read(f"results/E1165/v1/{v}/frame.json.gz")
        ids = {r["source_index"]:(old.u.admit(r,split),r["line"]) for r in frame}
        assert len(ids)==len(frame) and (len(ids),len({r[0]["group"] for r in ids.values()}))==(
            (682,43) if i==0 else (1575,45))
        identities[v] = [identity for identity,_ in ids.values()]
        observations[v] = cohort([(r["group"],old.u.words(line)) for r,line in ids.values()],audit)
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
        results[v] = []
        for lines in samples:
            budget()
            results[v].append(cohort(lines,audit))
        support[v] = prior.check_support(observations[v],results[v])
    assert total==88023
    ready = all(s["passes"] for s in support.values())
    summaries = {v:{k:prior.envelope(observations[v][k],[c[k] for c in results[v]])
                    for k in METRICS} for v in prior.VIEWS} if ready else {}
    return dict(outcome=decide(summaries) if ready else "UNASSESSABLE_SUPPORT",
                summaries=summaries,support=support,observed=observations,cohorts=results,
                identity=identities,surrogate_lines=total)


def selfcheck(audit):
    for a,b,value in (("at","at",False),("at","ta",False),("at","ad",True),
                      ("at","bat",True),("at","abt",True),("at","a",True),
                      ("at","toot",False),("cat","bat",True)):
        assert edit(a,b,audit)==edit(b,a,audit)==value
    tail = ["ab","a","ad","b","ab"]
    choices = []
    for order in permutations(tail):
        if list(map(len,order))==list(map(len,tail)):
            choices.append(sum(edit(a,b,audit) for a,b in zip(order,order[1:])))
    n,raw,expected = line_counts(["z",*tail],audit)
    assert n==4 and raw==3 and expected==Fraction(sum(choices),len(choices))


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    allowed = reg["sources"]
    old.sources_valid(allowed)
    assert allowed==base.load(old.LIST)["sources"]
    assert all(p not in allowed and base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    if preflight:
        print(f"{phase}: one-edit and labeled length-slot permutation fixtures passed")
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
            result = run(audit,read,budget)
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"near-edit conditional composition")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<16*1024**2
        base.write(output,result,True)
        budget()
        summaries = {v:{k:{a:b for a,b in s.items() if a!="values"} for k,s in r.items()}
                     for v,r in result["summaries"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       summaries=summaries,support=result["support"],surrogate_lines=result["surrogate_lines"],
                       outputs={output:base.sha(output)},sources_consumed=len(consumed),seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
