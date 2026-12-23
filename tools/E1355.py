"""Reuse the exact order-two sampler to test first-order concentration."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics.local_typeclass import LocalTypeclass
from tools.E1137_typeclass_oracle import TypeOracle
from tools import E1354 as prior

base, archive = prior.base, prior.archive
VIEWS = prior.VIEWS
FRAME = {v:f"results/E1165/v1/{v}/frame.json.gz" for v in VIEWS}
REG = "data/metadata/E1355_registration.json"
OUT = "results/E1355"
OLD = "results/E1354/producer.json.gz"
CLOSURE = "data/metadata/E1354_exposure_and_closure.json"


def encode(line):
    assert 5<=len(line)<=2050 and "_" not in line and "|" not in line
    return "|".join(line[1:-1].replace(" ","_"))+"|"


def decode(line,encoded,audit):
    if audit:
        parts = encoded.split("|")
        assert not parts[-1] and all(len(p)==1 for p in parts[:-1])
        middle = "".join(parts[:-1])
    else:
        assert len(encoded)%2==0 and all(c=="|" for c in encoded[1::2]) and "|" not in encoded[::2]
        middle = encoded[::2]
    return line[0]+middle.replace("_"," ")+line[-1]


def transitions(line,audit):
    if audit:
        return Counter(line[i:i+2] for i in range(len(line)-1))
    return Counter(a+b for a,b in zip(line,line[1:]))


def verify(line,sample,original,audit):
    words = prior.old.u.words(sample)
    assert len(line)==len(sample) and sample[:2]==line[:2] and sample[-2:]==line[-2:]
    assert transitions(sample,audit)==original
    return words[1:]


def classify(old,new):
    assert old=="CONCENTRATION_WITHIN_CONDITIONAL_REFERENCE"
    if new=="CONCENTRATION_WITHIN_CONDITIONAL_REFERENCE":
        return "CONCENTRATION_RETAINED_AT_ORDER_ONE"
    if new in ("CONDITIONAL_CONCENTRATION_UNDERPRODUCED","CONDITIONAL_CONCENTRATION_OVERPRODUCED"):
        return "ORDER_ONE_MISSES_WHERE_ORDER_TWO_RETAINS"
    return new


def run(audit,read,budget,checkpoint,partial):
    old = read(OLD)
    assert old["outcome"]=="CONCENTRATION_WITHIN_CONDITIONAL_REFERENCE"
    split = base.load("data/metadata/folio_split.json")
    observations, results, support, hashes = {},{},{},{}
    engine = TypeOracle if audit else LocalTypeclass
    count = 0
    for i,v in enumerate(VIEWS):
        frame = read(FRAME[v])
        identity = [prior.old.u.admit(r,split) for r in frame]
        assert identity==old["identity"][v]
        observations[v] = prior.cohort([dict(group=r["group"],words=r["line"].split(" ")[1:])
                                        for r in frame],audit,budget)
        assert observations[v]==old["observed"][v]
        cohorts = [[] for _ in range(39)]
        hashes[v] = {}
        for f in range(5):
            lines = [(r,transitions(r["line"],audit),engine(encode(r["line"])))
                     for r in frame if r["fold"]==f]
            for j in range(39):
                rng = Random(1355000+1000000*i+1000*f+j)
                h = sha256()
                for r,events,sampler in lines:
                    partial.update(view=v,fold=f,cohort=j,source_index=r["source_index"],completed_lines=count)
                    sample = decode(r["line"],sampler.sample(rng)["line"],audit)
                    words = verify(r["line"],sample,events,audit)
                    h.update(json.dumps([r["source_index"],sample],separators=(",",":")).encode("ascii")+b"\n")
                    cohorts[j].append(dict(group=r["group"],words=words))
                    count += 1
                hashes[v][f"{f}/{j}"] = h.hexdigest()
                budget()
            checkpoint(v,f,dict(completed_lines=count,fold=f,
                           sample_hashes={str(j):hashes[v][f"{f}/{j}"] for j in range(39)}))
        results[v] = [prior.cohort(lines,audit,budget) for lines in cohorts]
        support[v] = prior.check_support(observations[v],results[v])
    assert count==88023
    ready = all(s["passes"] for s in support.values())
    summaries = {v:prior.compare(observations[v],results[v]) for v in VIEWS} if ready else {}
    outcome = classify(old["outcome"],prior.decide(support,summaries))
    return dict(outcome=outcome,summaries=summaries,support=support,cohorts=results if ready else {},
                observed=observations if ready else {},hashes=hashes,generated_lines=count)


def main(audit,preflight):
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    sources = reg["sources"]
    train = base.load(prior.REG)["sources"]
    assert sources=={p:train[p] for p in FRAME.values()} | {OLD:base.load(CLOSURE)["files"][OLD]}
    assert reg["passes_per_file"]==dict(producer=1,auditor=1)
    for p,h in reg["bindings"].items():
        assert p not in sources and base.sha(p)==h
    if preflight:
        print(f"{phase}: exact two TRAIN frames and numeric order-two reference bound")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=sources,one_pass_each=True))
    start = time.monotonic()
    consumed,outputs,partial = [],{},{}
    def budget():
        assert time.monotonic()-start<300
    def read(path):
        budget()
        assert path in sources and path not in consumed
        name = "order_two_reference" if path==OLD else Path(path).parent.name
        base.write(f"{OUT}/{phase}/{name}_source_started.json",dict(path=path,digest=sources[path]))
        consumed.append(path)
        return json.loads(archive.read_once(path,sources[path]))
    def checkpoint(v,f,packet):
        base.write(f"{OUT}/{phase}/{v}_fold{f}_complete.json",packet)
        budget()
    try:
        result = run(audit,read,budget,checkpoint,partial)
        assert set(consumed)==set(sources)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"first-order concentration")
        output = f"{OUT}/{phase}.json.gz"
        base.write(output,result,True)
        outputs[output] = base.sha(output)
        budget()
        assert (ROOT/output).stat().st_size<=32*1024**2
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       support=result["support"],generated_lines=result["generated_lines"],
                       outputs=outputs,sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),partial=partial,outputs=outputs,sources_consumed=consumed,
                   remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
