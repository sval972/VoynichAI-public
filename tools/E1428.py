"""Freeze and transport q-count side dependence to the exact reused EVA scope."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import groupby
import io
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1307 as scope, E1411 as inputs, E1420 as count, E1427 as side

base, archive = side.base, side.archive
OUT = "results/E1428"
TRAIN = "data/metadata/E1428_train_registration.json"
REG = "data/metadata/E1428_registration.json"
AUTH = "data/metadata/E1428_standing_authority_application.json"
GRANT = scope.transport.GRANT
MODEL = f"{OUT}/TRAIN_producer.json"
CAP = 8*1024**2
EXPECTED = {"ZL_EVA": (307,10962), "IT_EVA": (702,26562)}


def slots(tail, k, audit):
    assert len(tail) == k-1 and 3 <= k <= 64
    early = max(0,k-4)//2
    if audit:
        return [((previous[-1],len(word),i >= early),word[0]=="q")
                for i,(previous,word) in enumerate(zip(tail[1:-2],tail[2:-1]))]
    return [((tail[i-1][-1],len(tail[i]),i-2 >= early),tail[i].startswith("q"))
            for i in range(2,len(tail)-1)]


def fit(frame,audit):
    events = []
    for r in frame:
        words = r["line"].split(" ")
        events.extend(slots(words[1:],len(words),audit))
    if audit:
        rows = {}
        for cell,entries in groupby(sorted(events),key=lambda e:e[0]):
            values = [q for _,q in entries]
            rows[cell] = len(values),sum(values)
    else:
        totals = Counter(c for c,_ in events)
        positives = Counter(c for c,q in events if q)
        rows = {c:(n,positives[c]) for c,n in totals.items()}
    return dict(lines=len(frame),targets=len(events),rows=[[list(c),*rows[c]] for c in sorted(rows)])


def train(read,audit):
    split = base.load(scope.SPLIT)
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    result = {}
    for v in base.VIEWS:
        frame = json.loads(read(inputs.corpus.frame_path(v)))
        base.validate_frame(frame,split,folds,base.ALPHABET)
        result[v] = fit(frame,audit)
        expected = (682,2979) if v == "ZL_EVA" else (1575,7992)
        assert (result[v]["lines"],result[v]["targets"]) == expected
    return result


def prepare(rows, model, audit):
    groups = defaultdict(lambda: defaultdict(list))
    table = {tuple(c):(n,q) for c,n,q in model["rows"]}
    assert len(table) == len(model["rows"])
    identities = []
    for r in rows:
        events = slots(r["tail"].split(" "),r["K"],audit)
        probs = []
        for c,_ in events:
            n,q = table.get(c,(0,0))
            a,b = 2*q+1,2*n+2
            probs.append(Fraction(a,b) if audit else a/b)
        q_count = sum(q for _,q in events)
        pair = count.likelihoods(probs,q_count,audit)
        informative = abs(pair[0]-pair[1]) > max(pair)*1e-12
        ident = {k:r[k] for k in ("source_index","locus","page","group","K","analysis_role")}
        ident.update(targets=len(events),q_count=q_count,informative=informative,count_factors=list(map(float,pair)))
        identities.append(ident)
        groups[r["group"]][r["page"]].append((side.factors.normalize(list(map(float,pair))),informative))
    info = {g:sum(sum(b for _,b in r) >= 2 for r in pages.values()) for g,pages in groups.items()}
    support = dict(lines=len(identities),groups=len(groups),targets=sum(r["targets"] for r in identities),
                   sides=sum(map(len,groups.values())),additional_lines=sum(len(r)-1 for p in groups.values() for r in p.values()),
                   informative_sides=sum(info.values()),informative_groups=sum(n > 0 for n in info.values()),
                   passes=sum(info.values()) >= 20 and sum(n > 0 for n in info.values()) >= 12)
    return dict(identities=identities,support=support),groups


def score(data,groups,audit,seed):
    ledger = []
    for g,pages in sorted(groups.items()):
        n = sum(len(r)-1 for r in pages.values())
        if n:
            gain = fsum(log2(side.shared_mass([p for p,_ in r],audit)) for r in pages.values())
            ledger.append(dict(group=g,glyphs=n,gain_bits=0. if abs(gain) <= n*1e-12 else gain))
    assert sum(r["glyphs"] for r in ledger) == data["support"]["additional_lines"]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    return data | dict(summary=sampler(ledger,seed)["summary"],group_scores=ledger)


def evaluate(read,grant,split,models,audit):
    parser = scope.transport.oracle.project if audit else scope.transport.production.project
    views = {}
    for v in base.VIEWS:
        projected = parser(io.BytesIO(read(scope.val_path(v))),grant,split,base.ALPHABET)
        assert (len(projected),sum(r["observed_glyphs"] for r in projected)) == EXPECTED[v]
        assert {r["group"] for r in projected} == set(grant["groups"])
        views[v] = prepare(projected,models[v],audit)
    if not all(d["support"]["passes"] for d,_ in views.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views={v:d for v,(d,_) in views.items()})
    results = {v:score(d,g,audit,1428000+i) for i,(v,(d,g)) in enumerate(views.items())}
    stats = [d["summary"] for d in results.values()]
    if all(s["mean"] > .01 and s["low"] > 0 for s in stats):
        outcome = "TRANSPORT_GAIN"
    elif all(s["mean"] < -.01 and s["high"] < 0 for s in stats):
        outcome = "TRANSPORT_LOSS"
    elif all(s["low"] >= -.01 and s["high"] <= .01 for s in stats):
        outcome = "SMALL_GAP"
    else:
        outcome = "UNRESOLVED"
    return dict(outcome=outcome,views=results)


def bindings(reg, prefix):
    for p,h in reg["bindings"].items():
        assert p.startswith(("tools/","src/","experiments/","data/metadata/",prefix))
        assert base.sha(p) == h,p


def selfcheck(audit):
    words = "x yy oy qa z qk end".split()
    expect = [(("y",2,False),True),(("a",1,True),False),(("z",2,True),True)]
    assert slots(words[1:],len(words),audit) == expect
    assert slots(["a","q"],3,audit) == []
    assert fit([dict(line=" ".join(words))],audit)["targets"] == 3
    a = count.likelihoods([Fraction(1,3)] if audit else [1/3],1,audit)
    assert abs(sum(map(float,a))/2-1/3) < 1e-12
    side.selfcheck(audit)


def main(stage,audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    if stage == "TRAIN":
        reg = base.load(TRAIN)
        allowed = inputs.sources()
        assert reg["sources"] == allowed
        bindings(reg,"results/E1428/")
    else:
        reg,grant,auth = (base.load(p) for p in (REG,GRANT,AUTH))
        scope.check_scope(reg,grant,auth)
        assert auth["registration_sha256"] == base.sha(REG) and auth["standing_grant_sha256"] == base.sha(GRANT)
        assert auth["question_item_id"] == grant["question_item_id"]
        bindings(reg,"results/E1428/")
        readiness = base.load("data/metadata/E1427_exposure_and_closure.json")
        assert readiness["closed"] and readiness["auditor"]["status"] == "AUDIT_PASS"
        assert readiness["auditor"]["outcome"] == "SIDE_TRANSPORT_READY"
        fit_receipt = base.load(f"{OUT}/TRAIN_auditor_complete.json")
        assert fit_receipt["status"] == "AUDIT_PASS" and fit_receipt["outcome"] == "TRAIN_FIT"
        model = base.load(MODEL)
        assert model == base.load(f"{OUT}/TRAIN_auditor.json")
        split = base.load(scope.SPLIT)
        assert all(split[g]["split"] == "validation" for g in grant["groups"])
        assert set(grant["pages"]) == {p for g in grant["groups"] for p in split[g]["pages"]}
        allowed = grant["sources"]
    if preflight:
        print(f"{stage}/{phase}: ownership, projection alignment and count-law checks passed")
        return
    mark = f"{OUT}/{stage}_{phase}"
    base.write(mark+"_started.json",dict(sources=allowed))
    start,consumed = time.monotonic(),[]
    try:
        with (ROOT/(mark+"_source_journal.jsonl")).open("x",encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=path,digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                return archive.read_once(path,allowed[path],cap=CAP)
            result = train(read,audit) if stage == "TRAIN" else evaluate(read,grant,split,model,audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        ext = ".json" if stage == "TRAIN" else ".json.gz"
        if audit:
            p = f"{OUT}/{stage}_producer{ext}"
            receipt = base.load(f"{OUT}/{stage}_producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p:base.sha(p)}
            other = base.load(p) if stage == "TRAIN" else base.readgz(p)
            base.near(result,other,"q side transport "+stage)
        output = mark+ext
        assert len(json.dumps(result)) < CAP
        base.write(output,result,stage != "TRAIN")
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",stage=stage,
                       outcome=result.get("outcome","TRAIN_FIT"),outputs={output:base.sha(output)},
                       sources_consumed=consumed,seconds=time.monotonic()-start)
        if stage == "VAL":
            receipt["views"] = {v:{k:d[k] for k in ("support","summary") if k in d} for v,d in result["views"].items()}
        base.write(mark+"_complete.json",receipt)
        print(f"{stage}/{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(mark+"_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("TRAIN" if "--train" in sys.argv else "VAL","--audit" in sys.argv,"--preflight" in sys.argv)
