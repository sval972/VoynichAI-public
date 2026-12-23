"""Transport length-matched repeat concentration to the standing EVA ledgers."""

import io
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1307 as scope, E1350 as train

base, archive = scope.base, scope.archive
GRANT = scope.transport.GRANT
REG = "data/metadata/E1353_registration.json"
AUTH = "data/metadata/E1353_standing_authority_application.json"
OUT = "results/E1353"
EXPECTED = {"ZL_EVA": (307,10962), "IT_EVA": (702,26562)}


def frozen():
    reg,grant,auth = (base.load(p) for p in (REG,GRANT,AUTH))
    scope.check_scope(reg,grant,auth)
    assert auth["registration_sha256"]==base.sha(REG)
    assert auth["standing_grant_sha256"]==base.sha(GRANT)
    assert auth["question_item_id"]==grant["question_item_id"]
    assert grant["human_instruction"]=="Authorize this test and matching routine tests within this boundary"
    for path,digest in reg["bindings"].items():
        assert path.startswith(("data/metadata/","tools/","experiments/","src/","tests/"))
        assert base.sha(path)==digest
    split = base.load(scope.SPLIT)
    assert all(split[g]["split"]=="validation" for g in grant["groups"])
    assert set(grant["pages"])=={p for g in grant["groups"] for p in split[g]["pages"]}
    return grant,split


def decide(summary):
    if not summary:
        return "UNASSESSABLE_REUSED_VAL_SUPPORT"
    if all(x["mean"]>.005 and x["low"]>0 for x in summary.values()):
        return "REPEAT_CONCENTRATION_TRANSPORT_SUPPORTED"
    if all(x["low"]>=-.005 and x["high"]<=.005 for x in summary.values()):
        return "REUSED_VAL_CONCENTRATION_WITHIN_ZERO_MARGIN"
    return "UNRESOLVED"


def run(audit,read,grant,split,budget):
    projection = scope.transport.oracle if audit else scope.transport.production
    cells,totals,identity = {},{},{}
    for v in base.VIEWS:
        data = projection.project(io.BytesIO(read(scope.val_path(v))),grant,split,train.base.ALPHABET)
        assert (len(data),sum(r["observed_glyphs"] for r in data))==EXPECTED[v]
        assert set(grant["groups"])=={r["group"] for r in data}
        rows = [dict(group=r["group"],words=r["tail"].split(" ")) for r in data]
        cells[v],totals[v] = train.select(rows,audit,budget)
        identity[v] = [{k:r[k] for k in ("source_index","locus","page","group","K")} for r in data]
    keys,support = train.support(cells,totals)
    summaries,views,resamples = {},{},None
    if all(x["passes"] for x in support.values()):
        views = {v:train.aggregate(cells[v],keys) for v in base.VIEWS}
        resamples = train.previous.paired(views,1353000,audit)
        summaries = resamples["summaries"]
    return dict(outcome=decide(summaries),summaries=summaries,support=support,views=views,
                cells=[dict(key=list(k),counts={v:train.total(cells[v][k]) for v in base.VIEWS}) for k in keys],
                identity=identity,resamples=resamples)


def main(audit,preflight):
    phase = "auditor" if audit else "producer"
    grant,split = frozen()
    sources = grant["sources"]
    if preflight:
        print(f"{phase}: exact standing ledgers and validation membership bound")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=sources,one_pass_each=True))
    start = time.monotonic()
    consumed,outputs = [],{}
    def budget():
        assert time.monotonic()-start<300
    def read(path):
        budget()
        assert path in sources and path not in consumed
        name = Path(path).parent.name
        base.write(f"{OUT}/{phase}/{name}_source_started.json",dict(path=path,digest=sources[path]))
        consumed.append(path)
        return archive.read_once(path,sources[path])
    try:
        result = run(audit,read,grant,split,budget)
        assert set(consumed)==set(sources)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"repeat concentration transport")
        output = f"{OUT}/{phase}.json.gz"
        base.write(output,result,True)
        outputs[output] = base.sha(output)
        budget()
        assert (ROOT/output).stat().st_size<=16*1024**2
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       summaries=result["summaries"],support=result["support"],
                       outputs=outputs,sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   outputs=outputs,sources_consumed=consumed,remaining_passes_retired=True))
        raise SystemExit(f"{phase}: original failure preserved ({type(error).__name__})") from None


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
