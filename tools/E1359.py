"""Decompose the frozen E1128 word-budget score at exact glyph length."""
from collections import defaultdict
import gzip
from hashlib import sha256
from io import BytesIO
import json
from math import fsum, log2, isclose
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1358 as prior

base = prior.base
OUT = "results/E1359"
REG = "data/metadata/E1359_registration.json"
CLOSURE = "data/metadata/E1358_exposure_and_closure.json"
METRICS = ("joint","conditional","extent","extent_minus_conditional")
INPUT_CAP = 16*1024**2


def sources():
    budget = base.load(prior.BUDGET_FREEZE)["bindings"]
    closure = base.load(CLOSURE)
    return {p:budget[p] for v in prior.VIEWS for p in
            [summary(v), *(prior.fit(v,f) for f in range(5))]} | {
            p:h for phase in ("producer","auditor") for p,h in closure[phase]["outputs"].items()}


def summary(v):
    return f"results/E1128/v1/{v}/summary.json"


def close(x,y):
    assert isclose(x,y,abs_tol=1e-10,rel_tol=1e-12),(x,y)


def decompose(joint,conditional):
    extent = joint-conditional
    return dict(joint=joint,conditional=conditional,extent=extent,
                extent_minus_conditional=extent-conditional)


def evaluate(archived, fits, projected, audit):
    fold_of = {j:f for f,fp in enumerate(fits) for j in fp["evaluation_source_indices"]}
    groups = {g["group"]:g for g in archived["groups"]}
    assert len(groups)==len(archived["groups"])==projected["groups"]
    assert all(fp["fold"]==f for f,fp in enumerate(fits))
    rows = projected["rows"]
    assert len(rows)==len({r["source_index"] for r in rows})==len(fold_of)==archived["lines"]
    assert set(fold_of)=={r["source_index"] for r in rows}
    assert sum(r["N"] for r in rows)==archived["glyphs"]
    for f,fp in enumerate(fits):
        fold_rows = [r for r in rows if fold_of[r["source_index"]]==f]
        assert len(fold_rows)==len(fp["evaluation_source_indices"])
        assert sorted({r["group"] for r in fold_rows})==fp["evaluation_groups"]
    by_group = defaultdict(list)
    for row in rows:
        g,n,k = row["group"],row["N"],row["K"]
        f = fold_of[row["source_index"]]
        assert groups[g]["fold"]==f and 3<=k<=n
        conditional = row["score"]
        if audit:
            curve = projected["curves"][str(f)][str(n)]
            conditional = log2(curve["WORD"][k-3])-log2(curve["CONTINUOUS"][k-3])
            close(conditional,row["score"])
        by_group[g].append((n,conditional))
    assert set(by_group)==set(groups)
    result = {}
    for g,rs in sorted(by_group.items()):
        packet = groups[g]
        assert packet["lines"]==len(rs) and packet["glyphs"]==sum(n for n,_ in rs)
        gain = -packet["gains"]["G_over_W"]
        loss_difference = packet["losses"]["GLYPH"]-packet["losses"]["WORD"]
        close(loss_difference,gain)
        joint = loss_difference if audit else gain
        result[g] = dict(lines=len(rs),**decompose(joint,fsum(s for _,s in rs)/len(rs)))
    for key,weight in (("equal_group",lambda _:1),("pooled",lambda r:r["lines"])):
        close(fsum(r["joint"]*weight(r) for r in result.values())/
              sum(map(weight,result.values())),-archived["gains"]["G_over_W"][key])
    return result


def verdict(summaries):
    if all(s["extent"]["mean"]>.05 and s["extent"]["low"]>0
           and s["extent_minus_conditional"]["low"]>0 for s in summaries.values()):
        return "EXTENT_DOMINANT"
    if all(s["conditional"]["mean"]>.05 and s["conditional"]["low"]>0
           and s["extent_minus_conditional"]["high"]<0 for s in summaries.values()):
        return "CONDITIONAL_DOMINANT"
    return "UNRESOLVED"


def run(read,audit):
    phase = "auditor" if audit else "producer"
    projected = read(f"{prior.OUT}/{phase}.json.gz")
    summaries,views = {},{}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    for i,v in enumerate(prior.VIEWS):
        groups = evaluate(read(summary(v)),[read(prior.fit(v,f)) for f in range(5)],
                          projected["views"][v],audit)
        views[v] = groups
        summaries[v] = {k:sampler([dict(group=g,glyphs=r["lines"],gain_bits=r[k]*r["lines"])
                                   for g,r in groups.items()],1359000+i)["summary"]
                        for k in METRICS}
        close(summaries[v]["conditional"]["mean"],projected["summaries"][v]["score"]["mean"])
    return dict(outcome=verdict(summaries),summaries=summaries,views=views)


def selfcheck():
    # Base probability at N=3 is .5. Word and glyph tilts give .4 and .2.
    # At N=3 the K=3 event changes from .5 to .75 under the word budget.
    row = decompose(log2((.4*.75)/(.2*.5)),log2(.75/.5))
    close(row["extent"],1)
    close(row["joint"],row["conditional"]+row["extent"])
    close(decompose(-2,-3)["extent"],1)
    archive = dict(lines=1,glyphs=4,groups=[dict(group="a",fold=0,lines=1,glyphs=4,
                   gains={"G_over_W":-2},losses={"WORD":3,"GLYPH":5})],
                   gains={"G_over_W":{"equal_group":-2,"pooled":-2}})
    fits = [dict(fold=0,evaluation_source_indices=[5],evaluation_groups=["a"])]
    projected = dict(groups=1,rows=[dict(source_index=5,group="a",N=4,K=3,score=1)],
                     curves={"0":{"4":{"WORD":[.5,.5],"CONTINUOUS":[.25,.75]}}})
    assert evaluate(archive,fits,projected,True)["a"]["extent"]==1
    projected["rows"][0]["source_index"] = 6
    try:
        evaluate(archive,fits,projected,False)
    except AssertionError:
        pass
    else:
        raise AssertionError("Mismatched source identity accepted")


def main(audit,preflight):
    selfcheck()
    reg = base.load(REG)
    assert reg["sources"]==sources() and len(reg["sources"])==14
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    allowed = {p:h for p,h in reg["sources"].items()
               if not p.startswith(prior.OUT+"/") or p.endswith("/"+phase+".json.gz")}
    assert len(allowed)==13
    if preflight:
        print("Synthetic decomposition and identity rejection passed. Bound 13 phase inputs.")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start = time.monotonic()
    consumed = []
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(p):
                assert time.monotonic()-start<60 and p in allowed and p not in consumed
                journal.write(json.dumps(dict(path=p,digest=allowed[p]))+"\n")
                journal.flush()
                consumed.append(p)
                with (ROOT/p).open("rb") as handle:
                    payload = handle.read(INPUT_CAP+1)
                assert len(payload)<=INPUT_CAP and sha256(payload).hexdigest()==allowed[p]
                if p.endswith(".gz"):
                    with gzip.GzipFile(fileobj=BytesIO(payload)) as handle:
                        payload = handle.read(INPUT_CAP+1)
                assert len(payload)<=INPUT_CAP
                return json.loads(payload)
            result = run(read,audit)
        assert set(consumed)==set(allowed) and time.monotonic()-start<60
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"extent decomposition")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<2*1024**2
        base.write(output,result,True)
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       summaries=result["summaries"],outputs={output:base.sha(output)},
                       sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
