"""Measure ordered interior fragment sharing for matched lag-one and lag-two donors."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import permutations, product
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as base, E1194 as archive
OUT = "results/E1394"
REG = "data/metadata/E1394_registration.json"
METRICS = ("lag1","lag2","gap","orientation1","orientation2","unordered1","unordered2")


def overlap(a,b,audit):
    left,right = list(zip(a,a[1:])),list(zip(b,b[1:]))
    if audit:
        observed = sum(x==y for x,y in product(left,right))
        swapped = sum(x==(y[1],y[0]) for x,y in product(left,right))
        labels_a = Counter((x,y) for i,x in enumerate(a) for j,y in enumerate(a) if i!=j)
        labels_b = Counter((x,y) for i,x in enumerate(b) for j,y in enumerate(b) if i!=j)
        probability = F(sum(n*labels_b[key] for key,n in labels_a.items()),len(a)*(len(a)-1)*len(b)*(len(b)-1))
        expected = probability*len(left)*len(right)
    else:
        ca,cb = Counter(left),Counter(right)
        observed = sum(n*cb[key] for key,n in ca.items())
        swapped = sum(n*cb[y,x] for (x,y),n in ca.items())
        x,y = Counter(a),Counter(b)
        common = x.keys() & y.keys()
        count = sum(x[i]*(x[j]-(i==j))*y[i]*(y[j]-(i==j)) for i,j in product(common,repeat=2))
        expected = F(count,len(a)*len(b))
    orientation = F(observed+swapped,2)
    assert 0 <= observed <= len(left)*len(right) and 0 <= expected <= len(left)*len(right)
    return observed,expected,orientation


def triples(words,audit):
    if audit:
        return ((i,words[i-2][1:-1],words[i-1][1:-1],words[i][1:-1]) for i in range(3,len(words)))
    cores = [word[1:-1] for word in words[1:]]
    return ((i,*triple) for i,triple in enumerate(zip(cores,cores[1:],cores[2:]),3))


def prepare(frame,audit):
    lines,eligible = [],[]
    reasons = Counter()
    for row in frame:
        words = row["line"].split(" ")
        record = {k:row[k] for k in ("source_index","locus","group","page","fold")}
        targets = []
        for i,remote,near,target in triples(words,audit):
            lengths = [len(remote),len(near),len(target)]
            status = "SHORT_CORE" if min(lengths)<2 else "DONOR_LENGTH_MISMATCH" if len(remote)!=len(near) else "MATCHED"
            entry = dict(index=i,lengths=lengths,status=status)
            targets.append(entry)
            reasons[status] += 1
            if status == "MATCHED":
                eligible.append((row["group"],near,remote,target,entry))
        assert len(targets)==len(words)-3
        lines.append(record | dict(targets=targets,words=len(words)))
    pairs = sum((len(near)-1)*(len(target)-1) for _,near,_,target,_ in eligible)
    groups = len({g for g,_,_,_,_ in eligible})
    assert len(eligible)==reasons["MATCHED"] and sum(reasons.values())==sum(r["words"]-3 for r in lines)
    support = dict(targets=len(eligible),groups=groups,opportunities=pairs,reasons=dict(reasons),
                   passes=len(eligible)>=120 and groups>=12 and pairs>=1000)
    return dict(support=support,lines=lines),eligible


def components(a,b):
    obs,inventory,orient = a
    obs2,inventory2,orient2 = b
    lag1,lag2 = obs-inventory,obs2-inventory2
    same1,same2 = obs-orient,obs2-orient2
    unordered1,unordered2 = orient-inventory,orient2-inventory2
    assert lag1 == same1+unordered1 and lag2 == same2+unordered2
    return lag1,lag2,lag1-lag2,same1,same2,unordered1,unordered2


def score(record,eligible,audit,seed):
    groups = defaultdict(lambda:[0,*[F() for _ in METRICS]])
    for g,near,remote,target,entry in eligible:
        a,b = overlap(near,target,audit),overlap(remote,target,audit)
        n = (len(near)-1)*(len(target)-1)
        assert n==(len(remote)-1)*(len(target)-1)
        entry.update(pairs=n,lag1=[a[0],str(a[1]),str(a[2])],lag2=[b[0],str(b[1]),str(b[2])])
        totals = groups[g]
        totals[0] += n
        for i,value in enumerate(components(a,b),1):
            totals[i] += value
    assert sum(r[0] for r in groups.values()) == record["support"]["opportunities"]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m:sampler([dict(group=g,glyphs=x[0],gain_bits=float(1000*x[i]))
                            for g,x in sorted(groups.items())],seed)["summary"] for i,m in enumerate(METRICS,1)}
    return record | dict(groups={g:[x[0],*(str(n) for n in x[1:])] for g,x in sorted(groups.items())},
                         metrics=list(METRICS),summaries=summaries)


def evaluate(read,audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(f"results/E1165/v1/{v}/frame.json.gz")
        base.validate_frame(frame,split,folds,base.ALPHABET)
        prepared[v] = prepare(frame,audit)
    if not all(r[0]["support"]["passes"] for r in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views={v:r[0] for v,r in prepared.items()})
    views = {v:score(*p,audit,1394000+i) for i,(v,p) in enumerate(prepared.items())}
    stats = [r["summaries"] for r in views.values()]
    outcome = "UNRESOLVED"
    if all(d[k]["mean"]>5 and d[k]["low"]>0 for d in stats for k in ("lag1","gap")):
        outcome = "NEIGHBOR_EXCESS"
    elif all(d["lag2"]["mean"]>5 and d["lag2"]["low"]>0 and d["gap"]["mean"]<-5 and d["gap"]["high"]<0 for d in stats):
        outcome = "REMOTE_EXCESS"
    elif all(d["gap"]["low"]>=-5 and d["gap"]["high"]<=5 for d in stats):
        outcome = "SMALL_LAG_GAP"
    return dict(outcome=outcome,views=views)


def direct_count(a,b):
    return sum(a[i:i+2] == b[j:j+2] for i in range(len(a)-1) for j in range(len(b)-1))


def selfcheck(audit):
    for a,b in (("aab","aba"),("abc","cba"),("aa","aa"),("abcd","bbcb")):
        outcomes = [direct_count(x,y) for x,y in product(list(permutations(a)),list(permutations(b)))]
        reversals = [direct_count(x,y) for x,y in product((a,a[::-1]),(b,b[::-1]))]
        assert overlap(a,b,audit) == (direct_count(a,b),F(sum(outcomes),len(outcomes)),F(sum(reversals),4))
    assert list(triples(["omit","abca","abda","acda","axya"],audit)) == [(3,"bc","bd","cd"),(4,"bd","cd","xy")]
    values = components(overlap("abc","abc",audit),overlap("cba","abc",audit))
    assert values[2] == 2 and values[5] == values[6]


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed == base.SOURCES and all(base.sha(p)==h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: exact labeled inventory, reversal and triple indexing fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start,consumed = time.monotonic(),[]
    cap = 4*1024**2
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=path,digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path,allowed[path],cap=cap))

            result = evaluate(read,audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p:base.sha(p)}
            base.near(result,base.readgz(p),"interior fragment lag")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < cap
        base.write(output,result,True)
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       views={v:{k:d[k] for k in ("support","summaries") if k in d} for v,d in result["views"].items()},
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
